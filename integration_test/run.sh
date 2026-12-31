#!/usr/bin/env bash
# The installed program as a real service, under hero_proc and with the real hero_router. First: make run, make models,
# make models-tts and make samples. All it makes has `test_` in its name, and is taken away again.
set -euo pipefail
cd "$(dirname "$0")"
bin=${PATH_BIN:-$HOME/hero/bin}/hvoice
socket=${PATH_SOCKETS:-$HOME/hero/var/sockets}/local/blood_voice/rpc_bin.sock
fail() { echo "WRONG: $*" >&2; exit 1; }
code() { local c=0; "$bin" "$@" >/dev/null 2>&1 || c=$?; echo $c; }

[ "$(code --status)" = 0 ] || fail "it does not run: make run"
[ "$(code --nonsense)" = 2 ] || fail "a wrong command is not 2"
python3 -I voice_test.py

"$bin" --stop >/dev/null
trap '"$bin" --start >/dev/null 2>&1 || true' EXIT
[ ! -e "$socket" ] || fail "a stopped server left its socket"
[ "$(code --status)" = 3 ] || fail "--status of a stopped service is not 3"
"$bin" --start >/dev/null
[ "$(code --status)" = 0 ] || fail "it does not start again"
echo "all good"
