# A recording

```bash
hvoice --file talk.wav --lang nl                    # each word with its start and end, in seconds
hvoice --file talk.wav --lang nl --paragraphs       # the text
hvoice --file talk.wav --lang nl --names "Incubaid, Mycelium"
hvoice --file talk.wav --lang nl --detect           # finds out the language, and takes nl when it is not sure
```

The words go to the output, and the times it took to the error output.

| Option | What it does |
|---|---|
| `--file FILE` | the WAV file, of any sample rate |
| `--lang CODE` | `en` `es` `it` `pt` `nl` `sv` `da` `no-Bokmål` `no-Nynorsk` `is` `af`. Without it: `en` |
| `--names "A, B"` | names and rare words to expect |
| `--detect` | finds out which of en, nl, es, it and pt it is |
| `--paragraphs` | the text in paragraphs, in place of the words |
| `--beam N` | how many texts it keeps while it searches: 4. With 1 it is a little faster, and names do not count |
| `--live` | what the window would show while someone speaks the file |
| `--floats` | calculates with 32-bit floats and not with 8 bits. Slower, and not better: it is for `make compare` |
| `--as-tinyasr` | exactly what tinyasr does: without the safety net below |

# Without a recording

```bash
hvoice --which en,nl talk1.wav talk2.wav            # the language of each file, and how sure it is (0 to 1)
hvoice --text notes.txt --lang nl                   # makes paragraphs in a text that you have
```

# The safety net

In a long recording the careful search sometimes stops: someone talks on, and no words come. tinyasr then loses whole
sentences. When there are more than 3 seconds of speech without a word, `hvoice` listens again. How much that helps stands in
[Results](05_results.md), under *One long recording*.

# In a program

```blood
let models = asr.Models.parse(model_bytes, vad_bytes)?
let t = asr.Transcription.new(models, "nl")?
t.expect(models, ["Incubaid", "Mycelium"])
t.push(samples)                                     // 16 kHz, one channel, as often as you like
t.finish()
while t.next(models) is .Some(words) { ... }

let where = asr.Paragraphs.parse(paragraph_bytes)?.breaks(texts, "nl")
let which = asr.Detector.parse(language_bytes, vad_bytes)?.detect(samples, ["en", "nl"])
```

For a microphone call `t.live(models)` first, then `push`, `next` and `preview` again and again.

# Text to speech

```bash
htts "Hello from Blood OS." -o hello.wav
hvoice speak "Hello from Blood OS." -o hello.wav
```

| Option | What it does |
|---|---|
| `-o, --out FILE` | output WAV path (24 kHz, 16-bit mono, default `out.wav`) |
| `-v, --voice NAME` | voice name (default `default`) |
| `-t, --temperature VAL` | sampling temperature (default `0.3`) |
| `-s, --seed N` | PRNG seed (default `4242424242424242`) |
| `-m, --model DIR` | model folder (default `~/hero/var/voice/phonon-31m-en`) |
| `--raw` | skip English text normalization |
| `--floats` | run Q8_0 transformer weights dequantized as 32-bit floats |
| `--list-voices` | list available voices and exit |

In Blood:

```blood
let m = tts.Models.load(dir)?
let pcm = tts.synthesize(m, "Hello from Blood OS.", "default")?
tts.write_wav("out.wav", pcm, tts.RATE)?
```
