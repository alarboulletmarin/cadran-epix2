DEVICE ?= epix2
KEY ?= $(HOME)/.connectiq/developer_key.der
BIN := $(shell connect-iq-sdk-manager sdk current-path --bin)

build: $(KEY)
	@mkdir -p bin
	"$(BIN)/monkeyc" -d $(DEVICE) -f monkey.jungle -o bin/cadran.prg -y $(KEY) -w

# Ouvrir d'abord le simulateur : make sim
run: build
	"$(BIN)/monkeydo" bin/cadran.prg $(DEVICE)

sim:
	"$(BIN)/connectiq" &

# Paquet pour la bêta privée
package: $(KEY)
	@mkdir -p bin
	"$(BIN)/monkeyc" -e -r -f monkey.jungle -o bin/cadran.iq -y $(KEY) -w

# Nécessite Pillow, numpy et cairocffi
assets:
	python3 tools/gen_assets.py
	python3 tools/preview.py

$(KEY):
	@mkdir -p $(dir $(KEY))
	openssl genrsa -out $(KEY:.der=.pem) 4096
	openssl pkcs8 -topk8 -inform PEM -outform DER -nocrypt -in $(KEY:.der=.pem) -out $(KEY)

.PHONY: build run sim package assets
