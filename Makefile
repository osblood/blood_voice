.DEFAULT_GOAL := build
export PATH := $(HOME)/.local/blood:$(PATH)
include lib.mk

BIN    := $(or $(PATH_BIN),$(HOME)/hero/bin)
MODELS := $(HOME)/hero/var/voice
FROM   := https://raw.githubusercontent.com/dkaraush/tinyasr/main/models
TTS_FROM := https://huggingface.co/gradium/phonon-31m-en/resolve/main
TTS_DIR  := $(MODELS)/phonon-31m-en

.PHONY: build check test models models-tts install push help
build: libs ## The programs, in target/hvoice and target/htts
	@[ -e package.lock ] || blood pkg lock
	@mkdir -p target
	@$(BLOOD_LIB)/scripts/build_window.py hvoice.main target/hvoice.new && mv -f target/hvoice.new target/hvoice
	@blood build --release htts.main -o target/htts.new && mv -f target/htts.new target/htts

check: libs ## Types, style and tests
	@blood --all-errors check && blood lint asr && blood lint mic && blood lint tts && blood lint htts && blood lint hvoice && $(MAKE) --no-print-directory test

test: libs ## The tests. Those of the model need `make models` and `make samples`
	@blood test --release asr && blood test --release mic && blood test --release tts && \
	if [ "$$(uname -s)" = Darwin ]; then blood test --release hvoice; \
	else $(MAKE) --no-print-directory build && \
	  (cd "target/window-$$(sed -n 's/.*toolchain: *"\([^"]*\)".*/\1/p' workspace.blood)" && blood test --release \
	    "hvoice.Speak asks for the language that was chosen, and Stop ends it" \
	    "hvoice.words come in, and Clear takes them away" \
	    "hvoice.a problem is shown, and it is ready again" \
	    "hvoice.the language stays the chosen one, unless one asks to find it out" \
	    "hvoice.a cut-off model is refused at every length" \
	    "hvoice.a new subject is a new paragraph, and a short text is one"); fi

models: ## The model for English, Spanish, Italian, Portuguese, for Dutch and the Nordic languages, and the small ones: speech, language, paragraphs (77 MB)
	@mkdir -p $(MODELS)
	@cd $(MODELS) && for f in en-es-it-pt.tzf.gz nl-sv-no-da-is-af.tzf.gz silero_vad.onnx.gz tinylid.bin.gz tinypar.tpar.gz; do \
	    [ -s $$f ] || { curl -fL --retry 3 -o $$f.part $(FROM)/$$f && gzip -t < $$f.part && mv $$f.part $$f; } || exit 1; done
	@ls -l $(MODELS)

models-tts: ## The Phonon 31M English Q8_0 TTS model, default voice, and tokenizer (~65 MB, Apache-2.0)
	@mkdir -p $(TTS_DIR)
	@cd $(TTS_DIR) && for f in config.json tokenizer.json default-voice.safetensors model.q8.gguf; do \
	    [ -s $$f ] || { curl -fL --retry 3 -o $$f.part $(TTS_FROM)/$$f && mv $$f.part $$f; } || exit 1; done
	@ls -lh $(TTS_DIR)

install: build ## Put hvoice and htts in ~/hero/bin
	@mkdir -p $(BIN) && cp target/hvoice $(BIN)/hvoice.new && mv -f $(BIN)/hvoice.new $(BIN)/hvoice && \
	cp target/htts $(BIN)/htts.new && mv -f $(BIN)/htts.new $(BIN)/htts

push: check libs-pushed ## make push M='why'
	@lab repo push . -m "$(M)"

help: ## This list
	@grep -hE '^[a-z-]+:.*##' Makefile lib.mk | sed 's/:.*## /\t/'

samples: ## Two short recordings for the tests, by the voices of a Mac
	@mkdir -p $(MODELS)
	@command -v say >/dev/null 2>&1 || { echo "make samples uses macOS 'say'; on Linux supply a 16 kHz mono WAV and run: hvoice --file sample.wav --lang en" >&2; exit 1; }
	@say -v Samantha -o $(MODELS)/test_en.wav --data-format=LEI16@16000 "Hello, this is a test of the speech recognizer. The quick brown fox jumps over the lazy dog. Can you hear me?"
	@say -v Xander -o $(MODELS)/test_nl.wav --data-format=LEI16@22050 "Goedemorgen. Vandaag praten we over het weer in Nederland. Morgen gaat het regenen, maar overmorgen schijnt de zon weer."
.PHONY: samples compare compare-setup

compare-setup: ## Once: builds tinyasr as the referee, and fetches recordings of real people (100 MB)
	@python3 tests/referee.py && python3 tests/get_speech.py

compare: build ## Compares with tinyasr on real voices, and writes docs/blood_voice_manual/05_results.md. PART="words names" for some
	@python3 tests/compare.py $(PART)
