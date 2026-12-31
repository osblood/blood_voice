# Use It from Elsewhere

The service `blood_voice` does the same for other programs, and for other Heroes: it writes recordings out, speaks text, and keeps the files. Start it once with `make run` in the repository, or with `hvoice --start`. hero_proc keeps it running.

## Two domains

| Domain | What it is for |
|---|---|
| `voice` | the work: `transcribe`, `speak`, `detect`, and `job_get`, `job_list`, `job_cancel`, `language_list`, `voice_list` |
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

There is one worker, and the jobs wait for each other: one job uses all cores. A call answers when its job is over, or after 20 seconds. With `wait_ms` you choose another time, up to 30 seconds; `0` answers at once.

When `state` is still `queued` or `running`, ask on with `job_get`. A recording that is being written shows the text so far. `job_cancel` stops it at the next sentence. Speech is made in one go, so there a cancelled job only leaves no file.

A restart of the service forgets the jobs. The files stay. At most 32 jobs wait at a time.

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

## Not yet

Speaking into it from elsewhere, with the words coming back while you talk. The service takes whole recordings; the window is what writes along.
