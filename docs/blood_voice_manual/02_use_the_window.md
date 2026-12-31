# Using the Window

The window `hvoice_ui` gives you live microphone dictation and fast WAV file transcription with automatic paragraph formatting, custom vocabulary hints, and one-click clipboard copy.

## 5-Minute Walkthrough

Go from a fresh checkout to your first live dictation and file transcript in five steps.

### 1. Download models and install

Run these once from the `blood_voice` repository:

```bash
make models       # downloads STT, VAD, language, and paragraph models (77 MB)
make models-tts   # optional: downloads Phonon 31M English TTS model (~65 MB)
make install      # builds and installs hvoice, hvoice_ui and htts into ~/hero/bin
```

Models are stored in `~/hero/var/voice` by default. If your system has a packaged copy at `/opt/hero-blood/share/voice` or you set `HERO_VOICE_MODELS_DIR`, `hvoice` finds them automatically.

### 2. Open the window

Launch `hvoice_ui` from your terminal or app launcher:

```bash
hvoice_ui
```

The window opens in the **Ready** state with the language strip, **Find out** toggle, **Speak** button, custom names field, and WAV file path field.

<!-- mdbooklet:image width="72%" align="center" caption="Figure 2: The Blood Voice window ready for dictation or a WAV file path." -->
![Blood Voice ready window on launch](img/empty.png)

### 3. Dictate live with your microphone

1. Select your language in the top strip (`English`, `Nederlands`, `Español`, `Italiano`, or `Português`). Blood Voice remembers your choice next time you open it.
2. Click **Speak**. On macOS, grant microphone permission to your terminal or app the first time prompted.
3. Talk normally. The green **Loudness** bar reacts to your voice, finished sentences appear chronologically under **Written** with timestamps, and the current in-progress words appear in the bottom preview bar about half a second behind you.
4. Click **Stop** when done. Blood Voice finalizes the last sentence, formats paragraphs, and displays the processing speed in the top-right status badge.

<!-- mdbooklet:image width="76%" align="center" caption="Figure 3: Live dictation showing the Stop button, Loudness meter, finalized lines, and the live preview bar at the bottom." -->
![Blood Voice actively listening and showing live preview text](img/listening.png)

### 4. Copy or clear your transcript

- Click **Copy** to place the full transcript on your clipboard, with a blank line separating each paragraph.
- Click **Clear** (available whenever you are not actively recording or reading) to clear previous lines and start fresh. If you press **Speak** or **Write it** without clearing first, new paragraphs append below earlier ones.

### 5. Transcribe a WAV file

Paste or type the path to any WAV file in the **Path of a WAV file** box and click **Write it**. Any standard sample rate is resampled automatically to 16 kHz mono; a minute of audio typically finishes in under a second on Apple Silicon.

## Custom Names and Rare Words

Enter names, product terms, or acronyms in the **Names to expect** field separated by commas (for example: `Incubaid, Mycelium, Kristalijn`). Blood Voice saves this list automatically to `~/hero/var/voice/names` and reloads it on every launch.

- Use it only for words the recognizer mishears; ordinary vocabulary needs no hint.
- Up to **64 names** take effect per session.
- Keep the list focused on words you genuinely expect in the session — every boosted word is slightly easier to trigger even when not spoken.

## Automatic Language Detection

Toggle **Find out** on before clicking **Speak** or **Write it** when you do not want to pick the language manually.

- **With the microphone:** Blood Voice listens for 4 seconds of speech (showing **Which language?** in the status badge), picks the best match among the five window languages, and then transcribes everything from the start — nothing from those first 4 seconds is lost.
- **With a WAV file:** Blood Voice checks up to the first 60 seconds of audio before transcribing.
- **Confidence threshold:** If confidence is **50% or lower**, Blood Voice falls back to your selected language tab and tells you why (`Not sure (perhaps ...): it writes in ...`). Your selected tab never changes on its own.

<!-- mdbooklet:image width="76%" align="center" caption="Figure 4: Language detection listening for the first four seconds of speech before starting transcription." -->
![Blood Voice detecting the spoken language](img/asking.png)

## Controls, Saved State, and Keyboard Navigation

<!-- mdbooklet:avoid-break-start -->

| Control or Key | Action |
|---|---|
| `Tab` / `Shift+Tab` | Move focus forward or backward through language tabs, toggles, buttons, and text fields |
| `Left` / `Right` / `Home` / `End` | Switch between the five language tabs when the tab strip has focus |
| `Space` / `Enter` | Activate the focused button (**Speak**, **Stop**, **Write it**, **Copy**, **Clear**) or toggle **Find out** |
| **Copy** button | Copies all paragraphs to the system clipboard separated by blank lines |
| **Clear** button | Empties the transcript and language-detection banner |
| Dismiss (`×`) on alert | Closes an error banner after reading it |
| Saved preferences | Language (`~/hero/var/voice/language`) and names (`~/hero/var/voice/names`) persist automatically across sessions |

<!-- mdbooklet:avoid-break-end -->

## Status Badges and Errors

The badge in the upper-right corner always tells you what the worker thread is doing:

<!-- mdbooklet:avoid-break-start -->

| Status badge | Meaning |
|---|---|
| **Ready** | Idle and ready for dictation or a file |
| **Getting ready** | Loading the language or paragraph model into memory (typically ~0.15–0.20 s) |
| **Which language? 0:03** | **Find out** is active and collecting 4 seconds of speech |
| **Listening 0:23** | Microphone is live; shows elapsed recording time |
| **Writing** | Transcribing a WAV file or finalizing speech after **Stop** |
| **53.4 s of sound, written in 3.7 s** | Completed successfully with audio duration and total compute time |

<!-- mdbooklet:avoid-break-end -->

When a file cannot be opened or the microphone fails, Blood Voice stays responsive and shows a dismissible danger banner directly below the file input.

<!-- mdbooklet:image width="74%" align="center" caption="Figure 5: Error alert shown when a WAV path cannot be read. Dismiss the alert or fix the path to try again." -->
![Blood Voice error alert for an unreadable WAV file](img/problem.png)

<!-- mdbooklet:page-break -->

## Troubleshooting

<!-- mdbooklet:avoid-break-start -->

| Symptom or message | Cause and fix |
|---|---|
| `The microphone gives only silence` | **macOS:** Open **System Settings → Privacy & Security → Microphone** and enable the terminal or host app that launched `hvoice`. Check that your input device is not muted. |
| `The microphone does not start (code ...)` | **Linux:** Ensure ALSA (`libasound.so.2`) is installed and a default capture device works (`arecord -l`). **macOS:** Check that no exclusive audio app has locked the microphone. |
| `No ... in .../var/voice` | STT models are missing. Run `make models` in `blood_voice`, or set `HERO_VOICE_MODELS_DIR` to a folder containing the `.tzf.gz` and `.onnx.gz` files. |
| `No TTS model in ...` | TTS model is missing. Run `make models-tts` in `blood_voice`, or pass `-m DIR` to `htts` / `hvoice speak`. |
| `Cannot read <path>` or `not a WAV file that can be read` | Verify the file exists and is uncompressed PCM WAV. Convert other formats first: `ffmpeg -i input.m4a -ar 16000 -ac 1 out.wav`. |
| Dutch speech comes out as English | Verify the selected language tab (or enable **Find out**). Note that English loanwords spoken inside a Dutch sentence intentionally stay English in the model. |
| A specific name is repeatedly misspelled | Add the exact spelling to **Names to expect** (comma-separated, up to 64 entries). |

<!-- mdbooklet:avoid-break-end -->

<!-- mdbooklet:page-break -->
