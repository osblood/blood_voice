# Run the tests

```bash
make test             # the parts, the models and the window. Needs: make models samples
make compare-setup    # once: builds tinyasr with Rust, and fetches recordings of real people (100 MB)
make compare          # compares both programs, and writes the tables in Results. About 5 minutes
make compare PART="words names"    # only some parts: words greedy long names language paragraphs speed
```

`make compare` stops with an error at any difference, prints it, and leaves the tables as they were.

# What is compared

tinyasr is the referee. Both programs get the same recording and the same question. **The same** means: each word is equal,
letter for letter, and each time stamp to 0.01 s.

| Part | What both must agree on |
|---|---|
| words | all words, with the careful search |
| greedy | all words, with the fast search |
| long | one recording of minutes: where it cuts, and what it keeps from one piece to the next |
| names | the words, with six names in the list: three that are said, and three that are not |
| language | which language it is, and how sure, to 0.001 |
| paragraphs | each place where a line or a paragraph begins |
| speed | nothing: it only measures, one program after the other |

The recordings are from [FLEURS](https://huggingface.co/datasets/google/fleurs) (Google, CC BY 4.0): people who read a sentence
aloud, in ordinary rooms. For Spanish and Italian they are audiobooks from
[Multilingual LibriSpeech](https://huggingface.co/datasets/facebook/multilingual_librispeech) (CC BY 4.0), five readers each.
What they read is known, so we can count the **wrong words** too: a word that is missing, too many or
other than what was read, without looking at capitals and punctuation. A number in figures counts as wrong when the text has it
in words.

# The referee uses the same arithmetic

tinyasr calculates with 8-bit numbers to be fast. blood_voice uses 32-bit floats. That gives now and then another word, and it
is not a mistake of either. So for the question *is the port right?* tinyasr is built with a switch that turns its 8-bit
arithmetic off. For the question *which one is better?* we compare with tinyasr as it is shipped.

How close they are inside, for one Dutch recording:

| Step | Largest difference |
|---|---|
| sound to 80 bands of tone | none: all 44,640 numbers are the same to the last bit |
| the output of the encoder | 0.000015, where the numbers are about 0.03 |

# What the unit tests look at

- the arithmetic, against simple versions of the same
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
| 8-bit arithmetic | only faster. Work on several cores is there, and gives the same result for any number of them |
| finding names in a loose text, such as a chat title | here one gives the names |
