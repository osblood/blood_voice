# How It Is Tested

Blood Voice verifies every layer — math kernels, model parsing, live UI state transitions, and real-world human speech — against `tinyasr` as an automated referee.

## Where It Comes From

The speech recognizer is a pure-Blood port of [tinyasr](https://github.com/dkaraush/tinyasr) (Rust) using the same quantized Zipformer2 / Zapformer models, Silero VAD, TinyLID language detector, and TinyPar paragraph segmenter. Text to speech uses the Apache-2.0 Gradium Phonon 31M Q8\_0 model implemented directly in Blood.

## Running the Test Suite

```bash
make test             # unit, model, and window harness tests (needs: make models samples)
make run && make test-integration   # the installed service, through hero_router
make compare-setup    # once: builds tinyasr in Rust and fetches real-voice datasets (100 MB)
make compare          # runs full referee comparison and updates Results (~5 minutes)
make compare PART="words names"   # subset: words greedy long names language paragraphs speed
```

`make compare` exits with an error on any parity mismatch and leaves [Results](05_results.md) unchanged until all checks pass.

On macOS, `make samples` uses `say` to generate `test_en.wav` and `test_nl.wav` in `~/hero/var/voice`. On Linux, `make test` runs `asr`, `mic`, `tts`, and the hostless window tests; you can verify end-to-end transcription on any 16 kHz mono WAV file (for example with `espeak-ng` and `ffmpeg`):

```bash
espeak-ng -w sample.wav "Hello world"
ffmpeg -y -i sample.wav -ar 16000 -ac 1 sample_16k.wav
hvoice --file sample_16k.wav --lang en --paragraphs
```

## Referee Comparison Against `tinyasr`

Both apps receive the exact same audio recordings and prompts. **The same** means every word matches character for character and every timestamp agrees within 0.01 seconds.

<!-- mdbooklet:avoid-break-start -->

| Suite | What both apps must agree on |
|---|---|
| `words` | Every word and timestamp with beam search (`--beam 4`) across 190 recordings in 10 languages |
| `greedy` | Every word and timestamp with greedy search (`--beam 1`) |
| `long` | Multi-minute recordings: segment cuts and carry-over context between chunks |
| `names` | 140 recordings with six names per list (three spoken, three distractors), using floats |
| `language` | Detected language and confidence score to `0.001` across 560 trials |
| `paragraphs` | Exact line and paragraph break positions across 12 texts in 10 languages |
| `speed` | Wall-clock timing comparison run back-to-back on the same machine |

<!-- mdbooklet:avoid-break-end -->

Recordings come from [FLEURS](https://huggingface.co/datasets/google/fleurs) (Google, CC BY 4.0) for real speakers in ordinary rooms, and [Multilingual LibriSpeech](https://huggingface.co/datasets/facebook/multilingual_librispeech) (CC BY 4.0) for Spanish and Italian audiobooks. Word error rate (WER) counts substitutions, deletions, and insertions ignoring case and punctuation.

## Benchmark Overview (30 December 2026)

With 32-bit floats (`--floats`), Blood Voice matches `tinyasr` on **190 of 190** recordings (100% identical words and timestamps). In everyday 8-bit quantized mode, Blood Voice achieves the exact same overall word error rate (**11.1%** across 4,603 words) while running 89×–188× faster than real time on an Apple M5 Max.

```chart
type  = "bar"
title = "Word Error Rate (%) Across 10 Languages (Lower Is Better)"
x     = ["IT", "SV", "DA", "NL", "IS", "AF", "PT", "NO", "EN", "ES"]

[[series]]
name = "blood_voice"
data = [18.6, 16.6, 16.3, 12.4, 11.0, 10.8, 9.6, 7.6, 7.2, 5.8]

[[series]]
name = "tinyasr"
data = [18.6, 17.5, 15.7, 12.1, 11.0, 10.8, 9.6, 7.6, 7.2, 6.0]
```

```chart
type  = "bar"
title = "Transcription Speed on Apple M5 Max (Seconds, Lower Is Better)"
x     = ["Dutch (6.6 min audio)", "English (5.9 min audio)"]

[[series]]
name = "blood_voice (all cores)"
data = [4.5, 1.9]

[[series]]
name = "tinyasr (1 core)"
data = [8.8, 3.2]

[[series]]
name = "tinyasr (6 cores)"
data = [3.5, 1.4]
```

<!-- mdbooklet:page-break -->

## Floats vs. 8-Bit Quantization

Both apps run 8-bit integer matrix products by default for speed. Because integer accumulation order varies across SIMD instruction sets, tiny rounding differences occasionally flip a single word — even among tinyasr's own CPU backends (`dot`, `i8mm`, `neon`).

<!-- mdbooklet:avoid-break-start -->

| Verification question | Method and pass criterion |
|---|---|
| Is the Blood port exact? | Both run 32-bit floats (`--floats`). All 190 recordings must match **word for word and timestamp for timestamp**. |
| Is 8-bit quality equal in practice? | Both run 8-bit mode. Word error rate must stay within 1% of tinyasr (actual: 511 vs. 511 wrong words out of 4,603). |

<!-- mdbooklet:avoid-break-end -->

Exact 8-bit word agreement across the 190 recordings on 30 December 2026:

<!-- mdbooklet:avoid-break-start -->

| Engine | tinyasr shipped (`dot`) | tinyasr `i8mm` | tinyasr `neon` |
|---|---|---|---|
| `blood_voice` | 169 / 190 | 175 / 190 | 176 / 190 |
| `tinyasr` shipped (`dot`) | 190 / 190 | 175 / 190 | 165 / 190 |
| `tinyasr` `i8mm` | 175 / 190 | 190 / 190 | 171 / 190 |

<!-- mdbooklet:avoid-break-end -->

Internal floating-point precision on a Dutch reference recording:

<!-- mdbooklet:avoid-break-start -->

| Pipeline stage | Largest numerical difference vs. tinyasr |
|---|---|
| Audio to 80 mel filterbank bands | `0` — all 44,640 numbers are bit-identical |
| Encoder output tensor | `0.000015` (values around `0.03`) |

<!-- mdbooklet:avoid-break-end -->

## Unit Tests and Scope

Automated unit tests cover:

- Matrix and quantization kernels (`f32`, `i8`, `i16`) against naive reference implementations.
- Punctuation, capitalization, and quote normalization rules from tinyasr.
- Custom name boosting (full names keep their bonus; partial matches return it cleanly).
- Truncated or corrupted model files (refused gracefully at every byte length, never crashing).
- End-to-end English and Dutch transcription at multiple sample rates, both file and simulated live streaming.
- Window UI harness tests covering Speak/Stop, Clear, error display/recovery, and language-detection state.

Not covered by automated tests: physical microphone hardware (test interactively by speaking), heavy background noise, music, and overlapping speakers.

## Intentionally Omitted from `tinyasr`

<!-- mdbooklet:avoid-break-start -->

| Feature in `tinyasr` | Why it is omitted in Blood Voice |
|---|---|
| LSTM models and spaceless languages | None of the supported European languages use them; unsupported model files are rejected with an error message |
| Streaming-only encoder sessions | The live window re-evaluates the open sentence with the full encoder for higher final accuracy |
| Extracting names from unstructured text | Users supply explicit comma-separated names directly in the window or via `--names` |

<!-- mdbooklet:avoid-break-end -->
