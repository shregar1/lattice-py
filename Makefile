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

lint:
	$(PYTHON) -m ruff check .

format-check:
	$(PYTHON) -m ruff format --check .

simulate:
	$(PYTHON) -m scripts.simulation --strict

check: lint format-check test simulate

.PHONY: adversarial
adversarial:
	$(PYTHON) -m pytest -q -rs
	$(PYTHON) -m scripts.simulation --strict
	$(PYTHON) -m pytest -q tests/adversarial_uploads.py
