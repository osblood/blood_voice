# What it is

Blood Voice writes down what people say. It runs on your own computer: no sound and no text leaves it.

![The window with a Dutch text](img/window.png)

| It can | How |
|---|---|
| write while you speak | the window, with the microphone of a Mac |
| write a recording | a WAV file, in the window or on the command line |
| make paragraphs | by itself, in texts of 300 characters and more |
| spell your names right | give it a list of names and rare words |
| find out the language | only when you ask for it |

**The language is the one you choose.** It does not change by itself, not even when it hears another one.

| Languages | Where |
|---|---|
| English, Dutch, Spanish, Italian, Portuguese | window and command line |
| Swedish, Danish, Norwegian, Icelandic, Afrikaans | command line |

It is a port of [tinyasr](https://github.com/dkaraush/tinyasr), a program in Rust, to the language Blood. The models are those
of tinyasr. [How it is tested](04_how_it_is_tested.md) tells how we know that both do the same.

# What it cannot do

- It makes mistakes: of the words that real people read aloud, it had about 1 in 14 wrong in English and 1 in 8 in Dutch. See
  [Results](05_results.md).
- It does not tell who is speaking.
- The microphone works on a Mac only. On Linux the recognizer is there, but not the microphone.
- It does not write languages without spaces, such as Chinese.
