# Pigeon Poop — math convenience targets (mirrors Stake SDK `make run GAME=...`)

GAME ?= pigeon_poop

.PHONY: run
run:
	cd math/games/$(GAME) && python3 run.py

.PHONY: ui-build
ui-build:
	cd ui && npm install && npm run build

.PHONY: clean
clean:
	rm -rf math/library/books/* math/library/lookup_tables/* math/library/publish_files/*
