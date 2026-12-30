#!/usr/bin/env python3
"""Compares hvoice with tinyasr, the program it is a port of, on recordings of real people. It writes the tables of the manual.

    compare.py            all parts
    compare.py words names   only those parts: words, greedy, names, language, paragraphs, long, speed

"The same" is: with 32-bit floats on both sides (hvoice --floats, and TINYASR_FLOAT=1, see referee.py) the words are equal, and
each time stamp to 0.01 s. That shows whether the port is right. As they are used, both calculate with 8 bits, and round in
another order: there we count word errors, against what the people read, without punctuation and capitals.
"""
import collections, concurrent.futures, datetime, os, platform, re, subprocess, sys, unicodedata, wave

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.expanduser("~/hero/var/voice")
DATA = f"{MODELS}/test_compare"
OURS = f"{HERE}/target/hvoice"
THEIRS = f"{DATA}/target/release/examples/referee"
OUT = f"{HERE}/docs/blood_voice_manual/05_results.md"
NAMES = {"nl": "Dutch", "en": "English", "pt": "Portuguese", "es": "Spanish", "it": "Italian", "sv": "Swedish", "da": "Danish",
         "no": "Norwegian", "is": "Icelandic", "af": "Afrikaans"}
NORTH = ("nl", "sv", "da", "no", "is", "af")
FIVE = ("en", "nl", "es", "it", "pt")
VAD = f"{DATA}/silero_vad.onnx"
failed = []


def plain(name, to):
    """tinyasr wants its files without gzip."""
    if not os.path.exists(f"{DATA}/{to}"):
        with open(f"{DATA}/{to}.part", "wb") as f: subprocess.run(["gunzip", "-c", f"{MODELS}/{name}"], stdout=f, check=True)
        os.rename(f"{DATA}/{to}.part", f"{DATA}/{to}")
    return f"{DATA}/{to}"


def model(lang): return plain("nl-sv-no-da-is-af.tzf.gz", "north.tzf") if lang in NORTH else plain("en-es-it-pt.tzf.gz", "south.tzf")


def code(lang): return {"no": "no-Bokmål"}.get(lang, lang)


def run(args, floats=True, cores=1):
    env = dict(os.environ, REFEREE_THREADS=str(cores))
    if floats: env["TINYASR_FLOAT"] = "1"
    r = subprocess.run(args, capture_output=True, text=True, env=env)
    if r.returncode: sys.exit(f"{' '.join(args)}\n{r.stderr[-600:]}")
    return r


def words(r):
    out = []
    for line in r.stdout.splitlines():
        a, b, w = line.split(" ", 2)
        out.append((w, float(a), float(b)))
    return out


def ours(path, lang, beam=4, names="", mend=False, floats=True):
    """`mend`: as the window does it, with our safety net for speech without words. Without: what tinyasr does, and no more."""
    return run([OURS, "--file", path, "--lang", code(lang), "--beam", str(beam)] + (["--names", names] if names else []) + ([] if mend else ["--as-tinyasr"]) + (["--floats"] if floats else []))


def theirs(path, lang, beam=4, names="", floats=True, cores=1): return run([THEIRS, "words", model(lang), VAD, path, code(lang), str(beam), names], floats, cores)


def bare(s): return re.sub(r"[^\w\s]", "", unicodedata.normalize("NFC", s.lower()).replace("-", " ")).split()


def errors(want, got):
    d = list(range(len(got) + 1))
    for i, x in enumerate(want, 1):
        before, d[0] = d[0], i
        for j, y in enumerate(got, 1): before, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, before + (x != y))
    return d[-1]


def same(what, a, b):
    """The words are the same, and the times too."""
    if [w[0] for w in a] != [w[0] for w in b]:
        failed.append(f"{what}\n    ours   {' '.join(w[0] for w in a)}\n    theirs {' '.join(w[0] for w in b)}")
        return False, False
    ok = all(abs(x[1] - y[1]) < 0.0051 and abs(x[2] - y[2]) < 0.0051 for x, y in zip(a, b))
    if not ok: failed.append(f"{what}: other times")
    return True, ok


def speech():
    out = []
    for lang in NAMES:
        if os.path.exists(f"{DATA}/speech/{lang}.tsv"):
            for line in open(f"{DATA}/speech/{lang}.tsv"):
                n, text = line.rstrip("\n").split("\t")
                out.append((lang, n, text, f"{DATA}/speech/{n}.wav"))
    return out


def percent(a, b): return f"{100 * a / b:.1f}%" if b else "-"


def table(head, rows): return "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in [head, ["---"] * len(head)] + rows)


def part_words(pool, beam=4):
    def one(p):
        lang, n, text, path = p
        a, b = words(ours(path, lang, beam)), words(theirs(path, lang, beam))
        c, d, e = words(theirs(path, lang, beam, floats=False)), words(ours(path, lang, beam, mend=True, floats=False)), words(ours(path, lang, beam, floats=False))
        w = bare(text)
        return lang, *same(f"{n}, beam {beam}", a, b), len(w), *(errors(w, bare(" ".join(x[0] for x in y))) for y in (d, c, e)), [x[0] for x in e] == [x[0] for x in c]
    sums = collections.OrderedDict()
    for lang, *v in pool.map(one, speech()):
        s = sums.setdefault(lang, [0] * 8)
        for i, x in enumerate([1, *v]): s[i] += x
    rows = [[NAMES[l], s[0], f"{s[1]} of {s[0]}", f"{s[2]} of {s[0]}", f"{s[7]} of {s[0]}", percent(s[4], s[3]), percent(s[5], s[3])] for l, s in sums.items()]
    t = [sum(s[i] for s in sums.values()) for i in range(8)]
    if t[6] > t[5] + t[3] / 100: failed.append(f"beam {beam}, 8 bits: {t[6]} wrong words, tinyasr {t[5]}, of {t[3]}")
    rows.append(["**All**", t[0], f"**{t[1]} of {t[0]}**", f"**{t[2]} of {t[0]}**", f"{t[7]} of {t[0]}", percent(t[4], t[3]), percent(t[5], t[3])])
    return table(["Language", "Recordings", "Same words, floats", "Same times, floats", "Same words, 8 bits", "Wrong words, blood_voice", "Wrong words, tinyasr"], rows)


def part_greedy(pool): return part_words(pool, 1)


def part_names(pool):
    """Each recording gets its own three longest words as the names, and the three of the next one as false ones."""
    def longest(text): return sorted(dict.fromkeys(w for w in bare(text) if len(w) > 5), key=lambda w: (-len(w), w))[:3]
    all_ = [s for s in speech() if s[0] in FIVE]
    def one(i):
        lang, n, text, path = all_[i]
        mine = longest(text)
        names = ",".join(mine + longest(all_[(i + 1) % len(all_)][2]))
        a, b, without = words(ours(path, lang, 4, names)), words(theirs(path, lang, 4, names)), words(ours(path, lang))
        got, had = (bare(" ".join(x[0] for x in y)) for y in (a, without))
        w = bare(text)
        return lang, *same(f"{n}, names", a, b), len(mine), sum(m in had for m in mine), sum(m in got for m in mine), len(w), errors(w, had), errors(w, got)
    sums = collections.OrderedDict()
    for lang, *v in pool.map(one, range(len(all_))):
        s = sums.setdefault(lang, [0] * 9)
        for i, x in enumerate([1, *v]): s[i] += x
    rows = [[NAMES[l], f"{s[1]} of {s[0]}", f"{s[2]} of {s[0]}", f"{s[4]} of {s[3]}", f"{s[5]} of {s[3]}", percent(s[7], s[6]), percent(s[8], s[6])] for l, s in sums.items()]
    return table(["Language", "Same words", "Same times", "Names right without the list", "with the list", "Wrong words without the list", "with the list"], rows)


def part_language(pool):
    lid = plain("tinylid.bin.gz", "tinylid.bin")
    os.makedirs(f"{DATA}/cut", exist_ok=True)
    all_ = [s for s in speech() if s[0] in FIVE]
    rows = []
    for seconds in (2, 4, 6, 0):
        paths = []
        for lang, n, _, path in all_:
            if seconds:
                to = f"{DATA}/cut/{n}_{seconds}.wav"
                with wave.open(path) as r, wave.open(to, "wb") as w:
                    w.setparams(r.getparams()); w.writeframes(r.readframes(16000 * seconds))
                path = to
            paths.append(path)
        half = [(paths[i::6], i) for i in range(6)]
        def ask(args): return lambda h: [l.split() for l in run(args + h[0]).stdout.splitlines()]
        got = []
        for args in ([OURS, "--floats", "--which", ",".join(FIVE)], [THEIRS, "lang", lid, VAD, ",".join(FIVE)]):
            r = [None] * len(paths)
            for (_, i), part in zip(half, pool.map(ask(args), half)): r[i::6] = part
            got.append(r)
        equal = 0
        for s, a, b in zip(all_, *got):
            ok = a[0] == b[0] and abs(float(a[1]) - float(b[1])) < 0.0011
            equal += ok
            if not ok: failed.append(f"{s[1]}, language, {seconds} s: ours {a}, theirs {b}")
        a = got[0]
        right = sum(x[0] == s[0] for s, x in zip(all_, a))
        sure = [(x[0] == s[0]) for s, x in zip(all_, a) if float(x[1]) > 0.5]
        rows.append([f"The first {seconds} s" if seconds else "All of it", f"{equal} of {len(all_)}", percent(right, len(all_)), percent(len(sure), len(all_)), percent(sum(sure), len(sure))])
    return table(["What it hears", "Same answer", "Right", "More than 50% sure", "Right when it is that sure"], rows)


def part_paragraphs(pool):
    par = plain("tinypar.tpar.gz", "tinypar.tpar")
    texts = [(l, f"{HERE}/tests/texts/{l}.txt") for l in ("en", "nl")]
    for lang in ("nl", "en", "pt", "es", "it", "sv", "da", "no", "is", "af"):
        s = [p for p in speech() if p[0] == lang]
        if not s: continue
        path = f"{DATA}/text_{lang}.txt"
        with open(path, "w") as f:
            for w in pool.map(lambda p: " ".join(x[0] for x in words(ours(p[3], lang))), s): f.write(w + "\n")
        texts.append((lang, path))
    def one(t):
        lang, path = t
        a = run([OURS, "--text", path, "--lang", code(lang)]).stdout.strip()
        b = run([THEIRS, "text", model("en"), VAD, par, code(lang), path]).stdout.strip()
        return a, b
    rows = []
    for (lang, path), (a, b) in zip(texts, pool.map(one, texts)):
        if a != b: failed.append(f"paragraphs of {path}\n--- ours\n{a}\n--- theirs\n{b}")
        rows.append([f"{NAMES[lang]}, {'a story' if '/tests/' in path else 'loose sentences'}", len(a.split()), len(re.split(r"\n+", a)), "yes" if a == b else "**no**"])
    return table(["Text", "Words", "Paragraphs", "Same places"], rows)


def join(lang):
    """All recordings of a language as one, 0.4 s apart."""
    path = f"{DATA}/long_{lang}.wav"
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
        for l, _, _, p in speech():
            if l == lang:
                with wave.open(p) as r: w.writeframes(r.readframes(r.getnframes()) + bytes(12800))
    return path


def part_long(pool):
    def one(lang):
        path = join(lang)
        a, b = words(ours(path, lang)), words(theirs(path, lang))
        d, c = words(ours(path, lang, floats=False)), words(ours(path, lang, mend=True, floats=False))
        text = bare(" ".join(s[2] for s in speech() if s[0] == lang))
        with wave.open(path) as r: minutes = r.getnframes() / 960000
        return [f"{NAMES[lang]}, {minutes:.1f} minutes", len(a), *("yes" if x else "**no**" for x in same(f"long {lang}", a, b)), *(percent(errors(text, bare(" ".join(x[0] for x in y))), len(text)) for y in (d, c))]
    return table(["Recording", "Words", "Same words, floats", "Same times, floats", "Wrong words as tinyasr", "Wrong words with the safety net"], list(pool.map(one, ("nl", "en"))))


def part_speed(_):
    """One after the other, each three times, and the best counts."""
    def best(f):
        got = [re.search(r"load (\d+) ms, sound (\d+) ms, words (\d+) ms", f().stderr) for _ in range(3)]
        return min(int(g[1]) for g in got), int(got[0][2]), min(int(g[3]) for g in got)
    rows = []
    for lang in ("nl", "en"):
        path = join(lang)
        a = best(lambda: ours(path, lang, mend=True, floats=False))
        b, c = (best(lambda: theirs(path, lang, floats=False, cores=n)) for n in (1, 6))
        rows.append([f"{NAMES[lang]}, {a[1] / 60000:.1f} minutes"] + [f"{x[2] / 1000:.1f} s ({x[1] / x[2]:.0f} times as fast as speech)" for x in (a, b, c)])
        rows.append([f"Loading the model for {NAMES[lang]}"] + [f"{x[0] / 1000:.2f} s" for x in (a, b, c)])
    return table(["", "blood_voice, all cores", "tinyasr, 1 core", "tinyasr, 6 cores"], rows)


PARTS = [("words", "The words"), ("greedy", "The words, with the fast search (`--beam 1`)"), ("long", "One long recording"),
         ("names", "Names to expect"), ("language", "Finding out the language"), ("paragraphs", "Paragraphs"), ("speed", "Speed")]


def main():
    wanted = sys.argv[1:] or [p for p, _ in PARTS]
    unknown = [w for w in wanted if w not in dict(PARTS)]
    if unknown or not os.path.exists(OURS) or not os.path.exists(THEIRS): sys.exit(__doc__ + "\nIt needs `make build`, and once `make compare-setup`.")
    plain("silero_vad.onnx.gz", "silero_vad.onnx")
    for lang in ("nl", "en"): model(lang)
    old = open(OUT).read() if os.path.exists(OUT) else ""
    chip = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True).stdout.strip() or platform.processor()
    out = []
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        for name, title in PARTS:
            if name in wanted:
                body = globals()[f"part_{name}"](pool)
                print(f"\n{title}\n{body}", flush=True)
            else:
                m = re.search(rf"^## {re.escape(title)}\n\n(.*?)(?=^## |\Z)", old, re.S | re.M)
                body = m[1].strip() if m else "Not measured yet."
            out.append(f"## {title}\n\n{body}\n")
    if failed:
        print(f"\n{len(failed)} differences:\n  " + "\n  ".join(failed))
        sys.exit(1)
    # Only what is all the same goes into the manual.
    with open(OUT, "w") as f:
        f.write(f"# Results\n\nWritten by `make compare` on {datetime.date.today():%d %B %Y}, on an {chip}. Do not change it by hand. How to read it: "
                f"[How it is tested](04_how_it_is_tested.md).\n\n" + "\n".join(out))
    print(f"\nok: all the same. Written to {OUT}")


if __name__ == "__main__": main()
