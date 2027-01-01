# What Blood Voice Is

**Blood Voice writes down what you say, and reads English text aloud, on your own computer.** It needs no internet, and no sound and no text leaves the machine.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hvoice` is one of them.

## Why we made it

You talk faster than you type. So you speak a letter, or you want to have a meeting on paper. But many apps that write down speech send the sound to a company first. Think of a letter of your doctor, or of a talk about money. That is not for others.

Your own computer can do this work. Then nobody has to hear it.

## What it does

| You can | With |
|---|---|
| speak, and see the words come | the window [`hvoice_ui`](02_use_the_window.md) |
| have a recording written out, in a WAV file | the window, or the command [`hvoice`](03_use_the_command_line.md) |
| get paragraphs by itself | both |
| have names spelled right more often: you give a list | both |
| let it find out the language. This is off until you ask for it | both |
| make speech of an English text, as a WAV file | the commands `htts` and `hvoice speak` |
| use all this from another app or another Hero | [the service](06_use_it_from_elsewhere.md) |

It writes ten languages. English, Dutch, Spanish, Italian and Portuguese are in the window. Swedish, Danish, Norwegian, Icelandic and Afrikaans are there for the command line and the service.

<!-- mdbooklet:image width="90%" align="center" caption="Figure 1: Blood Voice after transcribing 53.4 seconds of Dutch speech in 3.7 seconds, with automatic paragraph breaks and language detection." -->
![Blood Voice window showing a transcribed Dutch recording](img/window.png)

## How it fits together

<!-- mdbooklet:image width="100%" align="center" caption="Three programs, and two engines that are inside them" -->
![The window, the command with the service, and htts use speech to text and text to speech, with the models on your own disk](svg/parts.svg)

1. You use the window `hvoice_ui`, the command `hvoice`, or the small command `htts` that only makes speech.
2. The work is done inside these programs. First it looks where somebody speaks. Then it looks for the likeliest words, and makes sentences and paragraphs of them.
3. What it knows of a language is in *models*: files that you download once. After that it needs no internet.
4. `hvoice` is also a service. Other apps and other Heroes call it through your router. Their sound then comes to your machine, and each of them has files of its own.

## What makes it different

- **It stays at home.** You can pull out the network cable, and it goes on.
- **It stays in your language.** It writes in the one that you choose, and does not change by itself.
- **The engines are written in Blood,** our language, without C and without a library for machine learning. Only the window, and the contract inside `hvoice`, have a part in C.
- **It was compared with its example, word for word.** It is a port of [tinyasr](https://github.com/dkaraush/tinyasr), which is in Rust, with the same models. With the same arithmetic, all 190 recordings in ten languages gave the same words.

tinyasr is faster when it uses more cores. 6.6 minutes of Dutch take it 3.5 seconds with six cores, and Blood Voice 4.5 seconds with all cores, both on an Apple M5 Max. See [Results](05_results.md).

## How far it is

- **It works, and it makes mistakes.** About 1 word in 14 is wrong in English (7.2%), and 1 in 8 in Dutch (12.4%). That was measured with 40 recordings each, of real people who read aloud.
- **Not measured:** much noise, music, and people who talk at the same time.
- **The microphone works on a Mac.** On Linux it is built in, and was not tried on a real one yet.
- **It does not tell who speaks.**
- **Only WAV files,** and speech only in English. Languages without spaces between the words, such as Chinese, are not there.
- **It needs memory:** about 0.3 GB for a sentence, and up to 0.7 GB for a long recording.

## Where to go

| You want to | Read |
|---|---|
| install it, and speak | [Using the window](02_use_the_window.md) |
| use it in a script, or make speech | [Command line and library](03_use_the_command_line.md) |
| call it from an app or another Hero | [Use it from elsewhere](06_use_it_from_elsewhere.md), [The contract, drawn](07_contract.md) |
| know how good and how fast it is | [Results](05_results.md) |
| know how we checked that | [How it is tested](04_how_it_is_tested.md) |
