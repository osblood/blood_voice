# Command Line and Library

Both `hvoice` and `htts` run cleanly in scripts, pipelines, and headless servers without a graphical window. The window is an app of its own, `hvoice_ui`.

## Transcribing a Recording (`hvoice --file`)

```bash
hvoice --file talk.wav --lang nl                    # word-by-word with start/end seconds
hvoice --file talk.wav --lang nl --paragraphs       # formatted paragraphs
hvoice --file talk.wav --lang nl --names "Incubaid, Mycelium"
hvoice --file talk.wav --lang nl --detect           # auto-detect language, fallback to nl
hvoice --file talk.wav --lang en --live             # simulate live window streaming
```

Transcribed words go to `stdout`; timing statistics (`load`, `sound`, `words`, and detected language when `--detect` is used) go to `stderr` so you can pipe output cleanly into files or other commands.

<!-- mdbooklet:avoid-break-start -->

| Option | What it does |
|---|---|
| `--file FILE` | WAV file to transcribe (any standard sample rate from 4 kHz to 384 kHz) |
| `--lang CODE` | `en`, `es`, `it`, `pt`, `nl`, `sv`, `da`, `no-Bokmål`, `no-Nynorsk`, `is`, `af` (default: `en`) |
| `--names "A, B"` | Comma-separated list of names and rare words to boost (up to 64) |
| `--detect` | Detect among `en`, `nl`, `es`, `it`, `pt`; falls back to `--lang` if confidence ≤ 50% |
| `--paragraphs` | Print formatted paragraphs instead of timestamped word lines |
| `--beam N` | Beam search width (default: `4`). Use `1` for slightly faster greedy search (names are ignored at beam `1`) |
| `--live` | Print progressive 0.3 s previews (`t preview`) and finalized lines (`> text`) as the window would |
| `--floats` | Compute with 32-bit floats instead of 8-bit quantized arithmetic (slower; used for `make compare`) |
| `--as-tinyasr` | Disable the long-recording safety net to match tinyasr behavior identically |

<!-- mdbooklet:avoid-break-end -->

## Supported Languages

**Blood Voice always stays in the language you choose.** It never switches languages on its own unless you explicitly turn on **Find out** (window) or `--detect` (command line).

<!-- mdbooklet:avoid-break-start -->

| Feature | Languages | Where available |
|---|---|---|
| Speech to text | English, Dutch, Spanish, Italian, Portuguese | Window, command line and service |
| Speech to text | Swedish, Danish, Norwegian (Bokmål & Nynorsk), Icelandic, Afrikaans | Command line (`--lang`) and the service |
| Language detection | English, Dutch, Spanish, Italian, Portuguese | Desktop window (**Find out**) and CLI (`--detect`, `--which`) |
| Text to speech | English (Phonon 31M Q8\_0) | Command line (`htts`, `hvoice speak`) and the service |

<!-- mdbooklet:avoid-break-end -->

## Language Detection and Text Paragraphing

Use `hvoice` without transcribing speech to identify languages across multiple files or to segment an existing plain-text document into paragraphs:

```bash
hvoice --which en,nl talk1.wav talk2.wav            # prints "<lang> <confidence>" per file
hvoice --text notes.txt --lang nl                   # inserts line and paragraph breaks
```

## Long-Recording Safety Net

During beam search on long recordings, the decoder can occasionally stall when a speaker talks continuously without emitting tokens — upstream `tinyasr` loses whole sentences in that state. Whenever more than 3 seconds of active speech pass with zero words emitted, `hvoice` automatically resets and retries that segment. On the 6.6-minute Dutch benchmark in [Results](05_results.md) (*One long recording*), this drops word errors from 21.8% down to 15.0%.

<!-- mdbooklet:page-break -->

## Text to Speech (`htts` and `hvoice speak`)

Generate natural 24 kHz mono English WAV speech completely offline using the pure-Blood Phonon 31M Q8\_0 engine:

```bash
htts "Hello from Blood OS." -o hello.wav
hvoice speak "Hello from Blood OS." -o hello.wav
htts --list-voices
```

<!-- mdbooklet:avoid-break-start -->

| Option | What it does |
|---|---|
| `-o, --out FILE` | Output WAV file path (24 kHz, 16-bit signed mono; default: `out.wav`) |
| `-v, --voice NAME` | Voice preset name (default: `default`) |
| `-t, --temperature VAL` | Sampling temperature (default: `0.3`; lower is steadier, higher is more varied) |
| `-s, --seed N` | Deterministic PRNG seed (default: `4242424242424242`) |
| `-m, --model DIR` | Path to the Phonon model directory (default: auto-resolved) |
| `--raw` | Skip English text normalization (numbers, abbreviations) |
| `--floats` | Run Q8\_0 transformer weights dequantized as 32-bit floats |
| `--list-voices` | Print available voice names in the model directory and exit |
| `-h, --help` | Print command help and exit |

<!-- mdbooklet:avoid-break-end -->

## Model Discovery and Environment Variables

Both `hvoice` and `htts` locate models in this order:

1. `HERO_VOICE_MODELS_DIR` (if set; TTS checks both `$HERO_VOICE_MODELS_DIR/phonon-31m-en` and `$HERO_VOICE_MODELS_DIR`).
2. `~/hero/var/voice` (populated by `make models` and `make models-tts`).
3. `/opt/hero-blood/share/voice` (system-packaged Blood OS voice bundle).

`hvoice` also supports Hero standard flags (`--help`, `--version`, `--info`) and those of a service (`--start`, `--stop`, `--status`, `--logs`). `hvoice_ui` has `--debug`, and pictures without a screen (`--list-scenes`, `--scene NAME --snap FILE.png`).

<!-- mdbooklet:avoid-break-start -->

## Using `asr` and `tts` in Blood Apps

Import `lib/asr` and `lib/tts` directly from any Blood workspace (zero external ML libraries):

```blood
// Speech to text (16 kHz mono f32; for live mic call t.live(models) + preview())
let models = asr.Models.parse(model_bytes, vad_bytes)?
let t = asr.Transcription.new(models, "nl")?
t.expect(models, ["Incubaid", "Mycelium"])
t.push(samples)
t.finish()
while t.next(models) is .Some(words) { /* handle words */ }
let breaks = asr.Paragraphs.parse(paragraph_bytes)?.breaks(texts, "nl")
let guess = asr.Detector.parse(language_bytes, vad_bytes)?.detect(samples, ["en", "nl"])
// Text to speech (24 kHz mono f32 PCM -> WAV)
let tts_models = tts.Models.load(dir)?
let pcm = tts.synthesize(tts_models, "Hello from Blood OS.", "default")?
tts.write_wav("out.wav", pcm, tts.RATE)?
```

<!-- mdbooklet:avoid-break-end -->

<!-- mdbooklet:page-break -->
