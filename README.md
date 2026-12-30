# blood_voice

Speech to text on your own computer, written in the language Blood. Speak or give it a WAV file, and read what was said.
Nothing leaves the machine.

![The window, with a Dutch recording of which it found the language](docs/blood_voice_manual/img/window.png)

- **Fixed language:** it writes in the language that you choose. Finding it out is an option.
- **Paragraphs**, by itself.
- **Names:** give it a list of names and rare words, and it spells them right more often.

The manual: [what it is](docs/blood_voice_manual/01_what_it_is.md), [the window](docs/blood_voice_manual/02_use_the_window.md),
[the command line](docs/blood_voice_manual/03_use_the_command_line.md), [how it is tested](docs/blood_voice_manual/04_how_it_is_tested.md),
[results](docs/blood_voice_manual/05_results.md).

It is a port of [tinyasr](https://github.com/dkaraush/tinyasr) (Rust) to Blood. The models are those of tinyasr.

**What is Blood, and what is not:** all code in this repo is Blood, and the recognizer uses no C and no machine learning
library. The microphone calls AudioToolbox, a part of macOS. The window is drawn by `ui`, the toolkit that comes with
Blood, and that has a layer in Objective-C and C between Blood and macOS.

## Start

```bash
make models     # brings the models to ~/hero/var/voice (77 MB, once)
make install    # builds hvoice, and puts it in ~/hero/bin
hvoice          # opens the window
```

It needs Blood 0.0.26, and `blood_lib` and `poraui` beside this repo.

```bash
hvoice --file talk.wav --lang nl --paragraphs --names "Incubaid, Mycelium"
```

## Is it right?

`make compare` gives the same recordings to tinyasr and to blood_voice. They are of real people, in ten languages. With the
same arithmetic on both sides, all words, all times, all languages found and all paragraphs are the same.

| Compared with tinyasr | The same |
|---|---|
| words and times, 190 recordings in ten languages | 190 of 190 |
| words and times with a list of names, 100 recordings | 100 of 100 |
| which language it is, 400 questions | 400 of 400 |
| paragraphs, 10 texts | 10 of 10 |

Of the words that people read aloud, 7.2% was wrong in English and 12.4% in Dutch. tinyasr as shipped: 7.2% and 12.1%.

All tables are in the [results](docs/blood_voice_manual/05_results.md). On an Apple M5 Max a minute of Dutch takes 1.3
seconds and a minute of English 0.5. That is on all cores, and as fast as tinyasr on one. With 6 cores tinyasr, which uses
8-bit arithmetic, is more than twice as fast.

## How it works

```
sound ─► is there speech? ─► 80 bands of tone ─► encoder ─► search for the likeliest text ─► words, sentences, times
         (Silero VAD)         every 10 ms          (Zipformer2 or Zapformer)
```

It cuts the sound at pauses, and at 20 s at most. With a model loaded it takes about 0.5 GB of memory: tinyasr keeps the
model packed, and this one does not.

| Folder | What it holds |
|---|---|
| `lib/asr` | the recognizer. No dependencies |
| `lib/mic` | the microphone of a Mac, through AudioToolbox |
| `app` | `hvoice`: the window, the command line, and the worker that keeps the window free |

In `lib/asr`: `tensors` reads the model file, `matrix` is the arithmetic, `sound` the bands of tone, `speech` the VAD,
`encoder` and `zapformer` the two encoders, `model` the search, `names` the words to expect, `text` the rules of writing, and
`hear` puts it together. `language` finds out the language, and `paragraphs` makes the paragraphs.

To use it in another program:

```blood
let models = asr.Models.parse(model_bytes, vad_bytes)?
let t = asr.Transcription.new(models, "nl")?
t.push(samples)     // 16 kHz, one channel, as often as you like
t.finish()
while t.next(models) is .Some(words) { ... }
```

## Work on it

```bash
make samples    # two short recordings for the tests, by the voices of a Mac
make check      # types, style and tests
make compare    # against tinyasr, on real voices. Once before: make compare-setup
```

## Not here yet

- the microphone on Linux
- languages without spaces (Chinese, Khmer), and models with an LSTM
- 8-bit arithmetic: with as many cores, tinyasr is more than twice as fast

Licensed under the Apache License, Version 2.0: see [LICENSE](LICENSE) and [NOTICE](NOTICE).
