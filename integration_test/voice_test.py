"""What a caller elsewhere does: JSON through hero_router, to the domains `voice` and `vfs`. Called by run.sh."""
import http.client, json, os, re, socket, time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.environ.get("PATH_SOCKETS", os.path.expanduser("~/hero/var/sockets"))
SAMPLES = os.path.expanduser("~/hero/var/voice")


class Router(http.client.HTTPConnection):
    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(60)
        self.sock.connect(ROOT + "/local/hero_router/rpc.sock")


class Refused(Exception):
    def __init__(self, e):
        super().__init__(e["message"])
        self.code = e["code"]


def call(domain, method, params):
    c = Router("localhost")
    c.request("POST", f"/local/blood_voice/api/{domain}/rpc", json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}), {"content-type": "application/json"})
    a = json.loads(c.getresponse().read())
    c.close()
    if "error" in a:
        raise Refused(a["error"])
    return a["result"]


def voice(method, **req): return call("voice", method, {"req": req})
def vfs(method, **req): return call("vfs", method, {"req": {"vfs": "voice", **req}})


def refused(code, f):
    try:
        f()
    except Refused as e:
        assert e.code == code, (e.code, str(e))
        return
    raise AssertionError("it was not refused")


def read(path):
    e, out = vfs("entry_get", path=path), b""
    while len(out) < e["size"]:
        out += bytes(vfs("file_read", path=path, etag=e["etag"], offset=len(out), size=100_000))
    return out


def upload(path, data):
    # In JSON a byte is a number of up to four signs, and the router takes 2 MB.
    u = vfs("upload_open", path=path, check={"absent": False})["id"]
    for at in range(0, len(data), 400_000):
        call("vfs", "upload_write", {"req": {"upload": u, "offset": at, "data": list(data[at:at + 400_000])}})
    return call("vfs", "upload_commit", {"req": {"upload": u, "size": len(data)}})


def clean():
    for d in ["recordings", "texts", "speech"]:
        for e in vfs("dir_list", path=d)["items"]:
            if e["name"].startswith("test_"):
                vfs("path_delete", path=f"{d}/{e['name']}", check={"absent": False})


def words(s): return re.findall(r"\w+", s.lower())


def step(name, t0): print(f"  ok  {name} ({time.time() - t0:.1f} s)")


def main():
    clean()
    t = time.time()
    said = "Hello, this is a test of the voice service. It can speak now, and it runs on your own computer."
    j = voice("speak", text=said, name="test_said")
    assert j["state"] == "done" and j["path"] == "speech/test_said.wav", j
    wav = read(j["path"])
    assert wav[:4] == b"RIFF" and wav[8:12] == b"WAVE" and abs((len(wav) - 44) / 48000 - j["seconds"]) < 0.01
    again = voice("transcribe", data=list(wav), lang="en", name="test_said")
    assert words(again["text"]) == words(said), again["text"]
    assert read(again["path"]).decode() == again["text"] + "\n"
    step("speak, read the sound, and write it out: the same words", t)

    assert {l["code"] for l in call("voice", "language_list", {})} >= {"en", "nl", "sv", "af"}
    t = time.time()
    second = voice("speak", text=said, name="test_said")
    assert second["path"] == "speech/test_said_2.wav" and read(second["path"]) == wav
    step("a file that is there stays, and the same text gives the same sound", t)

    t = time.time()
    nl = open(SAMPLES + "/test_nl.wav", "rb").read()
    found = voice("detect", data=list(nl))
    assert found["lang"] == "nl" and found["sure"] > 0.5, found
    j = voice("transcribe", data=list(nl), lang="en", detect=True, name="test_nl")
    assert j["lang"] == "nl" and "Nederland" in j["text"], j
    step("it finds out the language", t)

    # A long recording: the parts one after another, then a job that one asks for.
    t = time.time()
    at = nl.index(b"data") + 8
    sound = nl[at:]
    long = nl[:4] + (at - 8 + 40 * len(sound)).to_bytes(4, "little") + nl[8:at - 4] + (40 * len(sound)).to_bytes(4, "little") + 40 * sound
    upload("recordings/test_long.wav", long)
    j = voice("transcribe", path="recordings/test_long.wav", lang="nl", name="test_long", wait_ms=0)
    assert j["state"] in ("queued", "running"), j["state"]
    # Files and lists answer meanwhile.
    t1 = time.time()
    vfs("dir_list", path="recordings")
    assert time.time() - t1 < 1
    while j["state"] in ("queued", "running"):
        j = voice("job_get", id=j["id"], wait_ms=5000)
    assert j["state"] == "done" and j["text"].count("Nederland") == 40, (j["state"], j["text"].count("Nederland"))
    assert abs(j["seconds"] - 40 * len(sound) / 2 / 22050) < 0.1 and j["lines"][-1]["end"] <= j["seconds"] + 0.5
    step(f"{j['seconds'] / 60:.1f} minutes, uploaded and written out in {j['took_ms'] / 1000:.1f} s", t)

    t = time.time()
    a = voice("transcribe", path="recordings/test_long.wav", lang="nl", name="test_stop", wait_ms=0)
    b = voice("speak", text=said, name="test_never", wait_ms=0)
    assert call("voice", "job_cancel", {"id": b["id"]})["state"] == "cancelled"
    call("voice", "job_cancel", {"id": a["id"]})
    a = voice("job_get", id=a["id"], wait_ms=10000)
    assert a["state"] == "cancelled" and a["took_ms"] < j["took_ms"], a["state"]
    assert not any(e["name"].startswith("test_never") for e in vfs("dir_list", path="speech")["items"])
    step("cancel: what waits never begins, what runs stops", t)

    t = time.time()
    def one(i):
        if i % 2: return words(voice("transcribe", data=list(wav), lang="en", name=f"test_many_{i}")["text"]) == words(said)
        return voice("speak", text=f"This is number {i}.", name=f"test_many_{i}")["state"] == "done"
    with ThreadPoolExecutor(20) as pool:
        assert all(pool.map(one, range(20)))
    step("20 calls at the same time", t)

    t = time.time()
    refused(-32602, lambda: voice("transcribe", data=list(nl), lang="xx"))
    refused(-32602, lambda: voice("transcribe", lang="en"))
    refused(-32002, lambda: voice("transcribe", path="recordings/test_none.wav", lang="en"))
    refused(-32602, lambda: voice("transcribe", path="../hero/recordings/test_long.wav", lang="en"))
    refused(-32602, lambda: voice("speak", text="hello", name="../test_out"))
    refused(-32602, lambda: voice("speak", text="hello", voice="nobody"))
    refused(-32002, lambda: voice("job_get", id="none"))
    bad = voice("transcribe", data=list(b"this is no sound"), lang="en")
    assert bad["state"] == "failed" and bad["error"], bad
    assert "lines" not in call("voice", "job_list", {})[0] or call("voice", "job_list", {})[0]["lines"] == []
    step("what is wrong is refused, with a reason", t)


try:
    main()
finally:
    clean()
