#!/usr/bin/env bash
# Two short recordings for the tests, by the voices of a Mac
set -e
cd "$(dirname "$0")/.."
mkdir -p $HOME/hero/var/voice
(
    set +e
    command -v say >/dev/null 2>&1 || {
        echo "make samples uses macOS 'say'; on Linux supply a 16 kHz mono WAV and run: hvoice --file sample.wav --lang en" >&2
        exit 1
    }
)
say -v Samantha -o $HOME/hero/var/voice/test_en.wav --data-format=LEI16@16000 "Hello, this is a test of the speech recognizer. The quick brown fox jumps over the lazy dog. Can you hear me?"
say -v Xander -o $HOME/hero/var/voice/test_nl.wav --data-format=LEI16@22050 "Goedemorgen. Vandaag praten we over het weer in Nederland. Morgen gaat het regenen, maar overmorgen schijnt de zon weer."
