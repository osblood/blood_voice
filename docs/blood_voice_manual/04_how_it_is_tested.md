# Run the tests

```bash
make test             # the parts, the models and the window. Needs: make models samples
make compare-setup    # once: builds tinyasr with Rust, and fetches recordings of real people (100 MB)
make compare          # compares both programs, and writes the tables in Results. About 5 minutes
make compare PART="words names"    # only some parts: words greedy long names language paragraphs speed
```

`make compare` stops with an error at any difference, prints it, and leaves the tables as they were.

On macOS, `make samples` uses `say` to create `test_en.wav` and `test_nl.wav` in `~/hero/var/voice`. On Linux, `make test` runs `asr` and `mic` tests (plus the hostless UI and model tests from the staged window workspace when built), and you can verify end-to-end transcription on any 16 kHz mono PCM WAV with `hvoice --file sample.wav --lang en --paragraphs` (for example, generated with `espeak-ng -w sample.wav "Hello world"` and `ffmpeg -y -i sample.wav -ar 16000 -ac 1 sample_16k.wav`).

# What is compared

tinyasr is the referee. Both programs get the same recording and the same question. **The same** means: each word is equal,
letter for letter, and each time stamp to 0.01 s.

| Part | What both must agree on |
|---|---|
| words | all words, with the careful search |
| greedy | all words, with the fast search |
| long | one recording of minutes: where it cuts, and what it keeps from one piece to the next |
| names | the words, with six names in the list: three that are said, and three that are not. All with floats |
| language | which language it is, and how sure, to 0.001 |
| paragraphs | each place where a line or a paragraph begins |
| speed | nothing: it only measures, one program after the other |

The recordings are from [FLEURS](https://huggingface.co/datasets/google/fleurs) (Google, CC BY 4.0): people who read a sentence
aloud, in ordinary rooms. For Spanish and Italian they are audiobooks from
[Multilingual LibriSpeech](https://huggingface.co/datasets/facebook/multilingual_librispeech) (CC BY 4.0), five readers each.
What they read is known, so we can count the **wrong words** too: a word that is missing, too many or
other than what was read, without looking at capitals and punctuation. A number in figures counts as wrong when the text has it
in words.

# With floats, and with 8 bits

Both programs calculate with 8-bit numbers to be fast. Then the last digit of a sum depends on the order of the work, and now
and then that gives another word. It is not a mistake of either: tinyasr has several 8-bit versions, for different processors,
and they differ as much from each other. So there are two questions:

| Question | How it is answered |
|---|---|
| Is the port right? | Both calculate with 32-bit floats: `hvoice --floats`, and a switch in tinyasr. All must be **the same** |
| Is it as good, as people use it? | Both with 8 bits. We count the wrong words. More than 1% more than tinyasr is an error |

How often 190 recordings gave the same words, with 8 bits, on 30 December 2026:

| | tinyasr as shipped (`dot`) | tinyasr `i8mm` | tinyasr `neon` |
|---|---|---|---|
| blood_voice | 169 | 175 | 176 |
| tinyasr as shipped (`dot`) | 190 | 175 | 165 |
| tinyasr `i8mm` | 175 | 190 | 171 |

Wrong words, of 4603: blood_voice 511, tinyasr as shipped 511, `i8mm` 513, `neon` 518.

How close they are inside with floats, for one Dutch recording:

| Step | Largest difference |
|---|---|
| sound to 80 bands of tone | none: all 44,640 numbers are the same to the last bit |
| the output of the encoder | 0.000015, where the numbers are about 0.03 |

# What the unit tests look at

- the arithmetic, against simple versions of the same: with floats, with 8 bits and with 16
- the rules for quotes, capitals and the ends of sentences, with the cases of tinyasr
- names: a whole name keeps its bonus, and a part of one gives all of it back
- damaged and cut-off model files: refused, never a crash
- English and Dutch from start to end, at two sample rates, as a file and as if from the microphone
- the window: what the buttons ask, and what it shows

# What is not tested

- **The microphone, by a program.** Speak to it to try it.
- Noise, music, and several people at once.

# What was not ported

| Of tinyasr | Why |
|---|---|
| models with an LSTM, and languages without spaces | none of our languages has them. Such a file is refused with a message |
| the session with a streaming encoder | the window hears the open sentence again instead, with the full model |
| finding names in a loose text, such as a chat title | here one gives the names |
