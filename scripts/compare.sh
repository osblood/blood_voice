#!/usr/bin/env bash
# Compares with tinyasr on real voices, and writes docs/blood_voice_manual/05_results.md. PART="words names" for some
set -e
cd "$(dirname "$0")/.."
python3 tests/compare.py ${PART:-}
