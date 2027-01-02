#!/usr/bin/env bash
# The model for English, Spanish, Italian, Portuguese, for Dutch and the Nordic languages, and the small ones: speech, language, paragraphs (77 MB)
set -e
cd "$(dirname "$0")/.."
mkdir -p $HOME/hero/var/voice
(
    set +e
    cd $HOME/hero/var/voice && for f in en-es-it-pt.tzf.gz nl-sv-no-da-is-af.tzf.gz silero_vad.onnx.gz tinylid.bin.gz tinypar.tpar.gz; do
        [ -s $f ] || {
            curl -fL --retry 3 -o $f.part https://raw.githubusercontent.com/dkaraush/tinyasr/main/models/$f && gzip -t < $f.part && mv $f.part $f
        } || exit 1
    done
)
ls -l $HOME/hero/var/voice
