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

## Example output

```
Pile     Cards   Bottom                       Top
-------------------------------------------------------------------------
pile_1      15   Jack of Spades (JS)          Queen of Clubs (QC)
pile_2       1   King of Spades (KS)          King of Spades (KS)
pile_3       2   King of Diamonds (KD)        3 of Spades (3S)
pile_4      30   King of Hearts (KH)          7 of Hearts (7H)
pile_5       4   King of Clubs (KC)           5 of Clubs (5C)
-------------------------------------------------------------------------
Total       52   across 5 pile(s)

Full log: logs/game-20261205T202235Z.jsonl
```

Each move is one line of JSON in the log file:

```json
{"time": "2026-12-05T20:22:36.101+00:00", "game_id": "20261205T202235Z", "step": 14, "event": "DRAW", "card": "KS", "deck_remaining": 47}
{"time": "2026-12-05T20:22:36.188+00:00", "game_id": "20261205T202235Z", "step": 15, "event": "NEW_PILE", "pile": "pile_2", "reason": "King starts a new pile"}
{"time": "2026-12-05T20:22:36.270+00:00", "game_id": "20261205T202235Z", "step": 16, "event": "DISCARD", "card": "KS", "pile": "pile_2", "face_down": true, "pile_count": 1, "action": "START_NEW_PILE", "rule": "King starts a new pile"}
```

---

## How it works

```mermaid
flowchart LR
    main[main.py] --> engine[game/engine.py]
    engine --> rules[game/rules.py]
    engine --> log[game/game_log.py]
    engine --> sdk[deckofcards_sdk]
    report[game/report.py] --> sdk
    main --> report
    sdk --> api[(deckofcardsapi.com)]
```

| Folder / file | What it does |
|---|---|
| `deckofcards_sdk/` | The SDK. One method per API call (`new_shuffled_deck`, `draw`, `add_to_pile`, `list_pile`), typed models (`Card`, `Deck`, `Pile`), its own error types, timeouts and retries. No game logic. |
| `game/rules.py` | **The rules of the game.** A list of rules, each saying *when* it applies and *what to do*. This is the only file to change to add a rule. |
| `game/engine.py` | The game loop: draw a card, ask the rules what to do, discard it face down. Has no card rules of its own. |
| `game/game_log.py` | Writes every move as JSON lines to `logs/`, and prints a readable version. |
| `game/report.py` | Fetches every pile from the API and prints its top card, bottom card and size. |
| `main.py` | Command-line entry point. |
| `tests/` | Unit tests. Use an in-memory fake API, so they are fast and need no internet. |
| `scripts/sdk_smoke_check.py` | Quick check of the SDK against the real API. |

### CI pipeline

GitHub Actions ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) has two lanes:

- **Every push and pull request:** run the tests on Python 3.10, 3.12 and 3.14, and build the Docker image.
- **On demand ("Run workflow") and daily:** play a real game against the live API and upload the JSON log as a downloadable artifact.

The live run is kept separate because the public API is outside our control. A slow or broken API should
not block a normal push; the unit tests already check the logic on every push.

---

## Design decisions

- **Rules are separate from the engine.** The engine asks `rules.decide(card)` what to do with every card.
  Changing the game means changing `rules.py`, not the game loop, and each rule can be tested on its own.
- **"Face down" is tracked by the game, not the API.** The API has no concept of face up or face down. Each
  discard is logged with `"face_down": true`, and card faces are only revealed in the final report.
- **Top of a pile = the last card added.** I checked this against the live API: it lists pile cards in the
  order they were added, and drawing from a pile takes the last one added.
- **A King drawn as the very first card stays in pile 1.** A new pile is only started if the current pile
  already has cards, so there is never an empty pile.
- **The game double-checks the API.** The API silently ignores some bad requests (for example, adding a card
  that hasn't been drawn) but still reports success. So the engine compares its own pile counts with the
  API's after every discard, and the report compares them again at the end. Any mismatch is logged as a
  `WARNING`.
- **The SDK handles the API's quirks in one place.** For example, drawing from an empty deck returns HTTP 200
  with `"success": false`; the SDK turns that into a `NotEnoughCardsError`. Network blips and 429/5xx
  responses are retried with backoff, and every request has a timeout.
- **Tests use a fake client.** The engine receives its client from outside (dependency injection), so the
  tests can pass in a fake one with a fixed card order. That makes them predictable, offline and fast.
- **Structured logs.** JSON lines can be searched with `grep` or `jq`, or shipped to a log platform, and
  every line carries the game ID and step number.

---

## How to add a new rule

Rules live in [`game/rules.py`](game/rules.py). They are checked top to bottom, and the first match wins.
If no rule matches, the card is discarded onto the current pile.

**Example 1: Queens also start a new pile**

```python
def is_queen(card: Card) -> bool:
    return card.value == "QUEEN"

RULES: list[Rule] = [
    Rule("King starts a new pile", when=is_king, action=Action.START_NEW_PILE),
    Rule("Queen starts a new pile", when=is_queen, action=Action.START_NEW_PILE),
]
```

**Example 2: any heart starts a new pile**

```python
def is_heart(card: Card) -> bool:
    return card.suit == "HEARTS"
```

and add `Rule("Heart starts a new pile", when=is_heart, action=Action.START_NEW_PILE)` to `RULES`.

**Example 3: a rule that needs a new action** (for example, "Aces go to their own pile")

1. Add the action to `Action` in `rules.py`, e.g. `ACES_PILE = "ACES_PILE"`.
2. Add the rule to `RULES`.
3. In `engine.py`, handle the new action in `play()` before the normal discard.
4. Add a test in `tests/test_engine.py` with a fixed card order.

After any change, run `pytest` and `python main.py --quiet`.

## Possible extensions

- Queens (or any face card) also start a new pile
- Aces go to their own separate pile
- Stop the game after the third King
- Limit the size of a pile, and start a new one when it is full
- Play with two decks (`deck_count=2`)
- Draw several cards at a time instead of one
- Shuffle each pile at the end, or deal the piles back into the deck
- Output the report as JSON or CSV for other tools
- Run on a schedule and send the report to a chat channel

---

## Use of AI

I used an AI assistant while building this. The prompts I used, and the decisions I made along the
way, are recorded in [PROMPTS.md](PROMPTS.md). Every change was run and tested locally and in CI before it
was committed.