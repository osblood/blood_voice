#!/usr/bin/env bash
# Once: builds tinyasr as the referee, and fetches recordings of real people (100 MB)
set -e
cd "$(dirname "$0")/.."
python3 tests/referee.py
python3 tests/get_speech.py
