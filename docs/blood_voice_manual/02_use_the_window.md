# Start

```bash
make models     # once: brings the models, 77 MB
make install    # builds hvoice, and puts it in ~/hero/bin
hvoice
```

# Speak

1. Choose the language. The window remembers it.
2. Press **Speak**. The first time macOS asks whether the program may use the microphone.
3. Talk. What you say appears at the bottom, about half a second behind you, and can still change. When a sentence is over it
   moves up into the text.
4. Press **Stop**.

**Copy** puts the whole text on the clipboard, with an empty line between paragraphs.

# Write a recording

Fill in the path of a WAV file, and press **Write it**. A minute of sound takes less than a second on a fast Mac.

# Names to expect

Fill in names and rare words, with commas between them: `Incubaid, Mycelium, Kristalijn`. The window remembers them.

- Use it for words that it gets wrong. Common words need no help.
- At most 64 names count.
- Keep the list short, and to what you really expect: a name on the list is also found a little sooner where it was not said.

# Find out the language

Switch on **Find out** before you press **Speak** or **Write it**. It first listens to 4 seconds of speech. Then it writes, all
from the start, and shows which language it found.

Is it not more than 50% sure, then it writes in the language that you chose, and says so. Your choice itself does not change.

![It listens which language it is](img/asking.png)

# When something is wrong

| You see | Do this |
|---|---|
| "The microphone gives only silence" | System Settings, Privacy & Security, Microphone: allow the program from which you started `hvoice` |
| "No ... in .../var/voice" | `make models` |
| Dutch becomes English | look which language is chosen. English words in a Dutch sentence stay English: the model is made that way |
| A name is wrong each time | put it in the list of names |
