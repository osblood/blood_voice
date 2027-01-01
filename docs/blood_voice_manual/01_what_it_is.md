# What Blood Voice Is

Blood Voice turns speech into text and text into speech directly on your own computer. No audio, transcript, or prompt leaves your machine.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hvoice` is one of them.

<!-- mdbooklet:image width="90%" align="center" caption="Figure 1: Blood Voice after transcribing 53.4 seconds of Dutch speech in 3.7 seconds, with automatic paragraph breaks and language detection." -->
![Blood Voice window showing a transcribed Dutch recording](img/window.png)

## Capabilities at a Glance

Blood Voice has three apps, written in Blood: **`hvoice`** (the command line, and the service that others call), **`hvoice_ui`** (the window) and **`htts`** (only English text to speech).

```mindmap
# Blood Voice
- Desktop Window (hvoice_ui)
  - Live microphone dictation
  - WAV file transcription
  - Automatic paragraphs
  - Custom names list (up to 64)
  - Optional language detection
- Command Line (hvoice)
  - Timestamped word output
  - Paragraph formatting
  - Language check (--which)
  - Text paragraphing (--text)
- Service (hvoice --server)
  - Jobs over binary RPC and JSON
  - Files as a drive (vfs)
  - Own files for each person
- Text to Speech (htts)
  - Offline Phonon 31M model
  - 24 kHz mono WAV output
  - Deterministic seed control
- Local & Private
  - Runs 100% offline
  - macOS AudioToolbox + Linux ALSA
  - ~0.3-0.7 GB RAM
```

<!-- mdbooklet:avoid-break-start -->

| Capability | How you use it |
|---|---|
| Write while you speak | Open the window `hvoice_ui` on macOS (AudioToolbox) or Linux (ALSA) |
| Transcribe a recording | Pass any WAV file in the window or via `hvoice --file` |
| Automatic paragraphs | Splits texts of 300 characters or more into paragraphs by topic |
| Spell names right | Give it a comma-separated list of names and rare words |
| Detect the language | Off by default; enable **Find out** or `--detect` only when needed |
| Use it from elsewhere | Call the service `blood_voice`: [Use It from Elsewhere](06_use_it_from_elsewhere.md) |
| Speak text aloud | Generate 24 kHz English WAV files offline with `htts` or `hvoice speak` |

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

## Origin and Accuracy

The speech recognizer is a pure-Blood port of [tinyasr](https://github.com/dkaraush/tinyasr) (Rust) using the same quantized Zipformer2 / Zapformer models, Silero VAD, TinyLID language detector, and TinyPar paragraph segmenter. Text to speech uses the Apache-2.0 Gradium Phonon 31M Q8\_0 model implemented directly in Blood. See [How It Is Tested](04_how_it_is_tested.md) and [Results](05_results.md) for word-for-word parity proofs and speed benchmarks.

## Current Limits

- **Recognition errors:** On real people reading aloud, error rates are about 7.2% in English (roughly 1 word in 14) and 12.4% in Dutch (roughly 1 word in 8). See [Results](05_results.md).
- **No speaker diarization:** Blood Voice transcribes what was said, not who spoke each line.
- **No spaceless scripts or LSTM models:** Languages written without word spaces (such as Chinese or Khmer) and LSTM-based model files are not supported and are refused with a clear message.
- **WAV input only:** Transcribed recordings must be WAV files (any standard sample rate from 4 kHz to 384 kHz; Blood Voice resamples to 16 kHz mono automatically). Convert MP3 or M4A recordings to WAV first with `ffmpeg`.
