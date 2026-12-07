# Shortcuts for common tasks. Run `make help` to see them all.
.PHONY: help install test run run-quiet smoke docker-build docker-run clean

PYTHON ?= python
IMAGE ?= deck-of-cards

help:  ## Show this list
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  make %-13s %s\n", $$1, $$2}'

install:  ## Install the app and test dependencies
	$(PYTHON) -m pip install -r requirements-dev.txt

test:  ## Run the offline tests
	$(PYTHON) -m pytest -v

run:  ## Play a game, showing every move
	$(PYTHON) main.py

run-quiet:  ## Play a game, showing only the final report
	$(PYTHON) main.py --quiet

smoke:  ## Check the SDK against the live API
	$(PYTHON) scripts/sdk_smoke_check.py

docker-build:  ## Build the Docker image
	docker build -t $(IMAGE) .

docker-run:  ## Play a game in Docker, keeping the log in ./logs
	mkdir -p logs
	docker run --rm -v "$(CURDIR)/logs:/app/logs" $(IMAGE) --quiet

clean:  ## Remove logs and Python caches
	rm -rf logs .pytest_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
