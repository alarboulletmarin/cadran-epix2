DEVICE ?= epix2
KEY ?= $(HOME)/.connectiq/developer_key.der
BIN := $(shell connect-iq-sdk-manager sdk current-path --bin)

build: $(KEY)
	@mkdir -p bin
	"$(BIN)/monkeyc" -d $(DEVICE) -f monkey.jungle -o bin/cadran.prg -y $(KEY) -w

# Open the simulator first: make sim
run: build
	"$(BIN)/monkeydo" bin/cadran.prg $(DEVICE)

sim:
	"$(BIN)/connectiq" &

# Same as build, without debug information (it holds local file paths)
release: $(KEY)
	@mkdir -p bin
	"$(BIN)/monkeyc" -r -d $(DEVICE) -f monkey.jungle -o bin/cadran.prg -y $(KEY) -w

# Package for a private beta on the Connect IQ store
package: $(KEY)
	@mkdir -p bin
	"$(BIN)/monkeyc" -e -r -f monkey.jungle -o bin/cadran.iq -y $(KEY) -w

# Needs Pillow, numpy and cairocffi
assets:
	python3 tools/gen_assets.py
	python3 tools/preview.py

# Product render for the README. Needs Blender, ImageMagick, and the same Python packages as assets
hero:
	@mkdir -p bin
	python3 tools/hero_face.py $(CURDIR)/bin/hero_face.png
	blender -b --factory-startup -P tools/hero_render.py -- $(CURDIR)/bin/hero_face.png $(CURDIR)/bin/hero.png 1920 1080 400
	magick bin/hero.png -quality 90 -strip docs/hero.jpg

$(KEY):
	@mkdir -p $(dir $(KEY))
	openssl genrsa -out $(KEY:.der=.pem) 4096
	openssl pkcs8 -topk8 -inform PEM -outform DER -nocrypt -in $(KEY:.der=.pem) -out $(KEY)

.PHONY: build release run sim package assets hero
