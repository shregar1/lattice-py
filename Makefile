.PHONY: install run test lint format-check simulate check migrate

PYTHON ?= .venv/bin/python

install:
	uv sync --locked --all-extras

run:
	$(PYTHON) main.py

migrate:
	$(PYTHON) -m migrations

test:
	$(PYTHON) -m pytest -q

lint: check-imports
	$(PYTHON) -m ruff check .

format-check:
	$(PYTHON) -m ruff format --check .

simulate:
	$(PYTHON) -m scripts.simulation --strict

check: lint format-check check-docstrings test simulate

.PHONY: adversarial
adversarial: check-imports
	$(PYTHON) -m pytest -q -rs
	$(PYTHON) -m scripts.simulation --strict
	$(PYTHON) -m pytest -q tests/adversarial_uploads.py

.PHONY: check-imports sort-imports
check-imports:
	$(PYTHON) scripts/check_imports.py

sort-imports:
	$(PYTHON) scripts/check_imports.py --fix

.PHONY: check-docstrings
check-docstrings:
	$(PYTHON) -m scripts.check_docstrings

.PHONY: wrk
wrk:
	$(PYTHON) -m utilities.wrk $(WRK_ARGS)

.PHONY: wrk-stress
wrk-stress:
	$(PYTHON) -m utilities.wrk --mode overload -c 1 32 64 65 100 256 512 1024 2048 -t 8 -d 30 $(WRK_ARGS)

.PHONY: wrk-sockets
wrk-sockets:
	$(PYTHON) -m utilities.wrk --mode overload -c 256 512 1024 2048 -t 8 -d 30 $(WRK_ARGS)

WRK_ENCODINGS ?= identity gzip br zstd
.PHONY: wrk-compression wrk-sustained wrk-spike wrk-soak
wrk-compression:
	$(PYTHON) -m utilities.wrk --mode normal --encoding $(WRK_ENCODINGS) -c 8 -t 4 -d 5 $(WRK_ARGS)

wrk-sustained:
	$(PYTHON) -m utilities.wrk --mode normal -c 16 -t 4 -d 60 $(WRK_ARGS)

wrk-spike:
	$(PYTHON) -m utilities.wrk --mode spike -c 4 256 4 -t 4 -d 5 $(WRK_ARGS)

wrk-soak:
	$(PYTHON) -m utilities.wrk --mode normal --reuse-worker -c 12 12 12 12 12 -t 4 -d 120 $(WRK_ARGS)
