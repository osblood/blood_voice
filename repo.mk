# blood_voice: speech to text and text to speech. The programs: hvoice (the server and the command line, folder server/),
# hvoice_ui (the window, folder ui/) and htts (only speaking, folder htts/). The service has the name blood_voice.
NAME     = hvoice
CONTRACT = blood_voice

MODELS   := $(HOME)/hero/var/voice
FROM     := https://raw.githubusercontent.com/dkaraush/tinyasr/main/models
TTS_FROM := https://huggingface.co/gradium/phonon-31m-en/resolve/main
TTS_DIR  := $(MODELS)/phonon-31m-en

##@ The other programs
.PHONY: ui htts app ui-run install-ui
ui: libs ## The window, in target/hvoice_ui
	@mkdir -p target
	@$(BLOOD_LIB)/scripts/build_window.py hvoice_ui.main target/hvoice_ui.new && mv -f target/hvoice_ui.new target/hvoice_ui

htts: libs ## The program that only speaks, in target/htts
	@mkdir -p target
	@$(BLOOD) build --release htts.main -o target/htts.new && mv -f target/htts.new target/htts

# The build farm makes `release` and then this one, and takes the programs that stand in target/.
app: ui htts

install-ui: app ## Build hvoice_ui and htts, and put them in ~/hero/bin
	@mkdir -p $(BIN) && for p in hvoice_ui htts; do cp target/$$p $(BIN)/$$p.new && mv -f $(BIN)/$$p.new $(BIN)/$$p || exit 1; done

# `make install` puts all three there: the standard recipe does hvoice.
install: install-ui

ui-run: ui ## Build the window and open it
	@target/hvoice_ui

##@ The models, and the comparison with tinyasr
.PHONY: models models-tts samples compare compare-setup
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

samples: ## Two short recordings for the tests, by the voices of a Mac
	@mkdir -p $(MODELS)
	@command -v say >/dev/null 2>&1 || { echo "make samples uses macOS 'say'; on Linux supply a 16 kHz mono WAV and run: hvoice --file sample.wav --lang en" >&2; exit 1; }
	@say -v Samantha -o $(MODELS)/test_en.wav --data-format=LEI16@16000 "Hello, this is a test of the speech recognizer. The quick brown fox jumps over the lazy dog. Can you hear me?"
	@say -v Xander -o $(MODELS)/test_nl.wav --data-format=LEI16@22050 "Goedemorgen. Vandaag praten we over het weer in Nederland. Morgen gaat het regenen, maar overmorgen schijnt de zon weer."
compare-setup: ## Once: builds tinyasr as the referee, and fetches recordings of real people (100 MB)
	@python3 tests/referee.py && python3 tests/get_speech.py

compare: release ## Compares with tinyasr on real voices, and writes docs/blood_voice_manual/05_results.md. PART="words names" for some
	@python3 tests/compare.py $(PART)
