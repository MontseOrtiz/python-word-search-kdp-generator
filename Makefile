PYTHON := python3
PIP := pip3
VENV := .venv
VENV_PYTHON := $(VENV)/bin/python3
VENV_PIP := $(VENV)/bin/pip3

.PHONY: venv install test run format lint

venv:
	$(PYTHON) -m venv $(VENV)

install:
	$(VENV_PIP) install -r requirements.txt

test:
	$(VENV_PYTHON) -m pytest

run:
	$(VENV_PYTHON) kdp_generator.py config/book.json words/animals.txt

format:
	$(VENV_PYTHON) -m black .

lint:
	$(VENV_PYTHON) -m ruff check .
