#!/usr/bin/env python3
"""Fetches 190 recordings of real people, with what they say, for compare.py: FLEURS of Google, and for Spanish and Italian
audiobooks from Multilingual LibriSpeech (both CC BY 4.0).

Needs a Mac for the audiobooks, as those are Opus: afconvert makes WAV of them. All go to ~/hero/var/voice/test_compare/speech, as LANG_NN.wav and LANG.tsv. What is there stays. The server refuses some
languages at some times: then the comparison goes on without them.
"""
import array, concurrent.futures, json, os, subprocess, time, urllib.error, urllib.request, wave

DIR = os.path.expanduser("~/hero/var/voice/test_compare/speech")
WANT = [("nl_nl", "nl", 40), ("en_us", "en", 40), ("pt_br", "pt", 20), ("spanish", "es", 20), ("italian", "it", 20),
        ("sv_se", "sv", 10), ("da_dk", "da", 10), ("nb_no", "no", 10), ("is_is", "is", 10), ("af_za", "af", 10)]
ROWS = "https://datasets-server.huggingface.co/rows?dataset={}&config={}&split={}&offset={}&length={}"


def get(url):
    for wait in (2, 5, 0):
        try: return urllib.request.urlopen(url, timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 422 or not wait: raise
        except OSError:
            if not wait: raise
        time.sleep(wait)


def as_16_bit(b, name):
    """From the 32-bit floats of FLEURS, 16 kHz, one channel, or from Opus."""
    if b[:4] == b"OggS":
        with open(f"{DIR}/{name}.opus", "wb") as f: f.write(b)
        subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", f"{DIR}/{name}.opus", f"{DIR}/{name}.part"], check=True)
        with open(f"{DIR}/{name}.part", "rb") as f: b = f.read()
        os.remove(f"{DIR}/{name}.opus"); os.remove(f"{DIR}/{name}.part")
        at = b.index(b"data")
        return b[at + 8:at + 8 + int.from_bytes(b[at + 4:at + 8], "little")]
    assert b[:4] == b"RIFF" and b[8:12] == b"WAVE"
    at = 12
    while b[at:at + 4] != b"data":
        if b[at:at + 4] == b"fmt ": kind, channels, rate = (int.from_bytes(b[at + i:at + i + n], "little") for i, n in ((8, 2), (10, 2), (12, 4)))
        at += 8 + int.from_bytes(b[at + 4:at + 8], "little")
    assert (kind, channels, rate) == (3, 1, 16000), (kind, channels, rate)
    n = int.from_bytes(b[at + 4:at + 8], "little")
    return array.array("h", (max(-32768, min(32767, round(v * 32768))) for v in array.array("f", b[at + 8:at + 8 + n // 4 * 4]))).tobytes()


def rows_of(config, lang, n, split):
    """The rows, each as the address of the sound and the text."""
    if lang in ("es", "it"):
        # Five readers: the pieces of one stand together.
        out = []
        for i in range(5): out += json.loads(get(ROWS.format("facebook%2Fmultilingual_librispeech", config, split, i * 220, n // 5)))["rows"]
        return [(r["row"]["audio"][0]["src"], r["row"]["transcript"]) for r in out]
    return [(r["row"]["audio"][0]["src"], r["row"]["transcription"]) for r in json.loads(get(ROWS.format("google%2Ffleurs", config, split, 0, n)))["rows"]]


def fetch(config, lang, n):
    if os.path.exists(f"{DIR}/{lang}.tsv"): return f"{lang}: there"
    why = ""
    for split in ("test", "validation"):
        try: rows = rows_of(config, lang, n, split)
        except OSError as e:
            why = str(e)
            continue
        lines = []
        for i, (address, text) in enumerate(rows):
            sound = as_16_bit(get(address), f"{lang}_{i:02d}")
            with wave.open(f"{DIR}/{lang}_{i:02d}.wav", "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(sound)
            lines.append(f"{lang}_{i:02d}\t{text}\n")
        # Last, so that a list is there only when all its sounds are.
        with open(f"{DIR}/{lang}.tsv", "w") as f: f.writelines(lines)
        return f"{lang}: {len(lines)}"
    return f"{lang}: not now ({why})"


if __name__ == "__main__":
    os.makedirs(DIR, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(4) as p:
        for line in p.map(lambda w: fetch(*w), WANT): print(line, flush=True)
