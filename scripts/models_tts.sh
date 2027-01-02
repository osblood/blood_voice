#!/usr/bin/env bash
# The Phonon 31M English Q8_0 TTS model, default voice, and tokenizer (~65 MB, Apache-2.0)
set -e
cd "$(dirname "$0")/.."
mkdir -p $HOME/hero/var/voice/phonon-31m-en
(
    set +e
    cd $HOME/hero/var/voice/phonon-31m-en && for f in config.json tokenizer.json default-voice.safetensors model.q8.gguf; do
        [ -s $f ] || {
            curl -fL --retry 3 -o $f.part https://huggingface.co/gradium/phonon-31m-en/resolve/main/$f && mv $f.part $f
        } || exit 1
    done
)
ls -lh $HOME/hero/var/voice/phonon-31m-en
