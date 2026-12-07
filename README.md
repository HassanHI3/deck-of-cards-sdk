# Deck of Cards SDK and discard-pile game

[![CI](https://github.com/HassanHI3/deck-of-cards-sdk/actions/workflows/ci.yml/badge.svg)](https://github.com/HassanHI3/deck-of-cards-sdk/actions/workflows/ci.yml)

A small Python SDK for the [Deck of Cards API](https://deckofcardsapi.com/), and a game built on top of it:
draw cards one by one from a shuffled deck, discard them face down, and start a new pile whenever a King
comes up. Every move is logged, and the game ends with a report of each pile.

---

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/HassanHI3/deck-of-cards-sdk.git
cd deck-of-cards-sdk
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python main.py            # play a game, showing every move
python main.py --quiet    # only show the final report
python main.py --debug    # also show every HTTP request the SDK makes
pytest                    # run the tests (offline, under a second)
```

Or with Docker:

```bash
docker build -t deck-of-cards .
docker run --rm deck-of-cards --quiet
docker run --rm -v "$PWD/logs:/app/logs" deck-of-cards   # keep the log file on your machine
```

