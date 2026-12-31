# blood_voice

Offline speech to text and text to speech on your own computer, written in the language Blood.
Nothing leaves the machine. In a window, on the command line, and as a service that others call.

![The window, with a Dutch recording of which it found the language](docs/blood_voice_manual/img/window.png)

- **Fixed language:** it writes in the language that you choose. Finding it out is an option.
- **Paragraphs**, by itself.
- **Speech** from English text, as a WAV file.
- **Remote:** other programs and other Heroes call it, and reach the recordings, texts and speech as files.
- **Names:** give it a list of names and rare words, and it spells them right more often.

The manual: [what it is](docs/blood_voice_manual/01_what_it_is.md), [the window](docs/blood_voice_manual/02_use_the_window.md),
[the command line](docs/blood_voice_manual/03_use_the_command_line.md),
[from elsewhere](docs/blood_voice_manual/06_use_it_from_elsewhere.md), [how it is tested](docs/blood_voice_manual/04_how_it_is_tested.md),
[results](docs/blood_voice_manual/05_results.md).

It is a port of [tinyasr](https://github.com/dkaraush/tinyasr) (Rust) to Blood. The models are those of tinyasr.

**What is Blood, and what is not:** all code in this repo is Blood, and the recognizer uses no C and no machine learning
library. The microphone calls AudioToolbox on macOS and ALSA on Linux, straight from Blood. Two things are not Blood. The
contract that is packed in `hvoice` goes in through a small C file that `make gen` writes, as in every service of ours. And
the window is drawn by `ui`, the toolkit that comes with Blood, which has a layer in C/Objective-C between Blood and the OS.

## Start

```bash
make models       # brings the STT models to ~/hero/var/voice (77 MB, once)
make models-tts   # brings the Phonon 31M Q8_0 TTS model to ~/hero/var/voice/phonon-31m-en (63 MB, once)
make run          # builds hvoice, hvoice_ui and htts, puts them in ~/hero/bin, and starts the service
hvoice_ui         # opens the window
htts "Hello from Blood OS." -o hello.wav
hvoice speak "Hello from Blood OS." -o hello.wav
```

It needs Blood 0.0.28, and `blood_lib` and `poraui` beside this repo.

```bash
hvoice --file talk.wav --lang nl --paragraphs --names "Incubaid, Mycelium"
```

## Is it right?

`make compare` gives the same recordings to tinyasr and to blood_voice. They are of real people, in ten languages. With the
same arithmetic (32-bit floats) on both sides, all words, all times, all languages found and all paragraphs are the same.

| Compared with tinyasr | The same |
|---|---|
| words and times, 190 recordings in ten languages | 190 of 190 |
| words and times with a list of names, 140 recordings | 140 of 140 |
| which language it is, 560 questions | 560 of 560 |
| paragraphs, 12 texts | 12 of 12 |

As people use them, both calculate with 8 bits. That rounds, and 169 of the 190 recordings then give the same words. The number
of mistakes is the same: 11.1% of the words that people read aloud, for both. In English 7.2% for both, in Dutch 12.4% here and
12.1% in tinyasr.

| Time on an Apple M5 Max | blood_voice, all cores | tinyasr, 1 core | tinyasr, 6 cores |
|---|---|---|---|
| 6.6 minutes of Dutch | 4.5 s | 8.8 s | 3.5 s |
| 5.9 minutes of English | 1.9 s | 3.2 s | 1.4 s |

All tables are in the [results](docs/blood_voice_manual/05_results.md).

## How it works

```
sound ─► is there speech? ─► 80 bands of tone ─► encoder ─► search for the likeliest text ─► words, sentences, times
         (Silero VAD)         every 10 ms          (Zipformer2 or Zapformer)
```

It cuts the sound at pauses, and at 20 s at most. It takes about 0.3 GB of memory for a sentence, and up to 0.7 GB for
a long recording.

| Folder | What it holds |
|---|---|
| `lib/asr` | the recognizer. No dependencies |
| `lib/tts` | pure-Blood Phonon 31M text-to-speech (flow-matching LM + Mimi decoder, 24 kHz WAV) |
| `lib/engine` | the models from their files, WAV files, and words as paragraphs: what the programs share |
| `lib/mic` | the microphone (AudioToolbox on macOS, ALSA on Linux) |
| `server` | `hvoice`: the service `blood_voice` and the command line. No window code |
| `ui` | `hvoice_ui`: the window, and what listens |
| `services/blood_voice` | the contract: the domains `voice` and `vfs` |
| `htts` | `htts`: lightweight standalone offline TTS command-line tool |

In `lib/asr`: `tensors` reads the model file, `matrix` is the arithmetic and `quant` that of 8 bits, `sound` the bands of tone, `speech` the VAD,
`encoder` and `zapformer` the two encoders, `model` the search, `names` the words to expect, `text` the rules of writing, and
`hear` puts it together. `language` finds out the language, and `paragraphs` makes the paragraphs.

To use it in another program:

```blood
let models = asr.Models.parse(model_bytes, vad_bytes)?
let t = asr.Transcription.new(models, "nl")?
t.push(samples)     // 16 kHz, one channel, as often as you like
t.finish()
while t.next(models) is .Some(words) { ... }

let tts_models = tts.Models.load(tts_dir)?
let pcm = tts.synthesize(tts_models, "Hello from Blood OS.", "default")?
tts.write_wav("out.wav", pcm, tts.RATE)?
```

## Work on it

```bash
make samples    # two short recordings for the tests, by the voices of a Mac
make check      # types, style and tests
make test-integration   # the running service, through hero_router. Once before: make run
make compare    # against tinyasr, on real voices. Once before: make compare-setup
```

## Not here yet

- live dictation from elsewhere: the service takes whole recordings; only the window writes while you speak
- speech in other languages than English, and sound files other than WAV
- the microphone on Linux: it compiles, and was not tried on a real one since it is all in Blood
- languages without spaces (Chinese, Khmer), and models with an LSTM

Licensed under the Apache License, Version 2.0: see [LICENSE](LICENSE) and [NOTICE](NOTICE).
