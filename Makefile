# Shortcuts for common tasks. Run `make help` to see them all.
.PHONY: help install test run run-quiet smoke docker-build docker-run clean

PYTHON ?= python
IMAGE ?= deck-of-cards

help:  ## Show this list
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  make %-13s %s\n", $$1, $$2}'

install:  ## Install the app and test dependencies
	$(PYTHON) -m pip install -r requirements-dev.txt
