# Use It from Elsewhere

The service `blood_voice` does the same for other programs, and for other Heroes: it writes recordings out, speaks text, and keeps the files. Start it once with `make run` in the repository, or with `hvoice --start`. hero_proc keeps it running.

## Two domains

| Domain | What it is for |
|---|---|
| `voice` | the work: `transcribe`, `speak`, `detect`, live dictation with `listen_start`, `listen_push`, `listen_end`, and `job_follow`, `job_get`, `job_list`, `job_cancel`, `language_list`, `voice_list` |
| `vfs` | the files, by the interface that all Hero services share. hero_router also shows it as a network drive |

Programs call it over binary RPC. For everything else hero_router takes JSON, at `/local/blood_voice/api/<domain>/rpc`:

```bash
curl -s --unix-socket ~/hero/var/sockets/local/hero_router/rpc.sock \
  http://localhost/local/blood_voice/api/voice/rpc -H 'content-type: application/json' -d '{
    "jsonrpc": "2.0", "id": 1, "method": "speak",
    "params": {"req": {"text": "Hello from Blood Voice.", "name": "hello"}}}'
```

The answer has `"state": "done"` and `"path": "speech/hello.wav"`. To write that out again:

```json
{"jsonrpc": "2.0", "id": 2, "method": "transcribe",
 "params": {"req": {"path": "speech/hello.wav", "lang": "en"}}}
```

## Each question is a job

There is one worker for recordings and speech, and those jobs wait for each other: one job uses all cores. A call answers when its job is over, or after 20 seconds. With `wait_ms` you choose another time, up to 30 seconds; `0` answers at once.

When `state` is still `queued` or `running`, ask on with `job_get`. A recording that is being written shows the text so far. `job_cancel` stops it at the next sentence. Speech is made in one go, so there a cancelled job only leaves no file.

A restart of the service forgets the jobs. The files stay. At most 32 jobs wait at a time.

## Speak, and read along

Another program has the microphone, and the words come back while somebody speaks:

1. `listen_start` with `lang`, and `sample_rate` when it is not 16000. It gives a job.
2. Follow that job: `GET /local/blood_voice/api/voice/events?id=<job>` on hero_router is a stream of events.
3. `listen_push` for each piece of sound, best 0.1 to 0.5 seconds. `at` is the number of bytes that you sent before. The sound is 16-bit little-endian PCM, one channel, without a header.
4. `listen_end` when the speaker is done. It gives the whole text, which is then also a file in `texts`.

| Event | What to do with it |
|---|---|
| `VoiceNews` | keep your lines up to `from`, and put its `lines` after them. `soon` is what is being said now, and may still change |
| `VoiceJob` | the end: the whole text, with its last words |

A line is finished when the speaker pauses. Until then its words are in `soon`.

**Without a stream** it works too: each `listen_push` answers with all that was written until then.

**When an answer is lost,** send the same piece again with the same `at`: it is not counted twice. When a stream breaks, ask `job_get` and follow again.

Eight people can speak at the same time, for four hours at most. Long recordings that are written out meanwhile do not hold them up. After 60 seconds without a push a dictation ends by itself, and its text is kept.

`job_follow` works for the other jobs as well: a long recording then shows its text as it grows.

## The files

| Folder in the drive `voice` | What is in it |
|---|---|
| `recordings` | what you put there yourself, to have it written out |
| `texts` | the text of each recording |
| `speech` | the sound of each text |

A file has the `name` that you give, or else the date and time. One that is there already is never written over: the next one is `hello_2.wav`. A recording that you send along in `data` is not kept.

**Read a file:** `entry_get` gives its size and `etag`, and `file_read` with that `etag` gives up to 1,000,000 bytes at a time.

**Bring a long recording:** `upload_open`, `upload_write` for each part, `upload_commit`, and then `transcribe` with its `path`. It must be a WAV file, of any sample rate.

**In JSON a byte is a number** from 0 to 255 in a list, and the router takes no more than 2 MB of JSON. So send parts of at most 400,000 bytes there. Over binary RPC a part can have 1,000,000 bytes.

## Who may

| Who calls | What they can do |
|---|---|
| this Hero itself, and its admins | everything. They share one set of files, and see those of others in the drive `everyone` |
| another person or Hero | what hero_router lets them. They have files and jobs of their own, and see no others |
| somebody without a name | nothing |

## All types and methods

They are drawn in [The Contract, Drawn](07_contract.md).
