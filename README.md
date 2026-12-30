# blood_voice

Speech to text on your own computer, written in the language Blood. Speak or give it a WAV file, and read what was said.
Nothing leaves the machine.

![The window, after a Dutch and an English recording](docs/images/window.png)

It is a port of [tinyasr](https://github.com/dkaraush/tinyasr) (Rust) to Blood. The models are those of tinyasr.

**What is Blood, and what is not:** all code in this repo is Blood, and the recognizer uses no C and no machine learning
library. The microphone calls AudioToolbox, a part of macOS. The window is drawn by `ui`, the toolkit that comes with
Blood, and that has a layer in Objective-C and C between Blood and macOS.

## Start

```bash
make models     # brings the models to ~/hero/var/voice (72 MB, once)
make install    # builds hvoice, and puts it in ~/hero/bin
hvoice          # opens the window
```

It needs Blood 0.0.26, and `blood_lib` and `poraui` beside this repo.

**In the window:** choose the language, press **Speak**, and talk. What you say appears while you speak, and moves to the
list when the sentence is over. It shows a word only when it heard it twice, so the text is about half a second behind
you. It remembers the language. The first time, macOS asks whether the program may use the microphone.

![While someone speaks (a prepared example)](docs/images/listening.png)

**On the command line** it gives each word with its start and end, in seconds:

```console
$ hvoice --file talk.wav --lang nl
0.00 0.40 Goedemorgen,
0.68 0.72 mijn
...
```

With `--live` it shows what the window would show while someone speaks the file.

## Languages

| Model | In the window | Also in the model |
|---|---|---|
| `en-es-it-pt` | English, Spanish, Italian, Portuguese | |
| `nl-sv-no-da-is-af` | Dutch | Swedish, Norwegian, Danish, Icelandic, Afrikaans (not tried yet) |

You choose the language yourself: it does not find out which one is spoken. English words in a Dutch sentence stay English,
and a whole English sentence too, also when Dutch is chosen: the models are made that way.

## How good is it

We compared it with tinyasr on six recordings made with computer voices: two in English, and one each in Spanish, Italian,
Portuguese and Dutch. With the standard settings **all words are the same**. Some word times differ, by 0.12 s at most.

| On an Apple M5 Max, one thread | blood_voice | tinyasr |
|---|---|---|
| 41.7 s of English | 1.8 s | 0.6 s |
| 9.3 s of Dutch | 0.5 s | 0.2 s |
| Loading a model | 0.2 s | 0.07 s |

How well it understands real voices, noise and accents was not measured here; tinyasr publishes figures for its models.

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
`encoder` and `zapformer` the two encoders, `model` the search, `text` the rules of writing, and `hear` puts it together.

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
```

## Not here yet

- the microphone on Linux
- languages without spaces (Chinese, Khmer), and models with an LSTM
- finding out which language is spoken, paragraphs, and lists of names to expect
- 8-bit arithmetic and more threads: tinyasr is up to three times as fast

Licensed under the Apache License, Version 2.0: see [LICENSE](LICENSE) and [NOTICE](NOTICE).
