.PHONY: install run test lint

PYTHON ?= .venv/bin/python

install:
	$(PYTHON) -m pip install -e ".[dev]"

run:
	$(PYTHON) main.py

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check .
