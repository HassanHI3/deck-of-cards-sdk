"""Quick check that the SDK works against the live API.

Run from the repo root:  python scripts/sdk_smoke_check.py
"""

import sys
from pathlib import Path

# Let this script import the SDK from the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from deckofcards_sdk import DeckOfCardsClient, NotEnoughCardsError  # noqa: E402

client = DeckOfCardsClient()

deck = client.new_shuffled_deck()
print(f"New deck {deck.deck_id}: {deck.remaining} cards, shuffled={deck.shuffled}")

result = client.draw(deck.deck_id, count=3)
print("Drew:", ", ".join(str(c) for c in result.cards), f"| {result.remaining} left")

for card in result.cards:
    count = client.add_to_pile(deck.deck_id, "pile_1", [card])
    print(f"Added {card.code} to pile_1 -> {count} card(s)")

pile = client.list_pile(deck.deck_id, "pile_1")
print(f"pile_1: bottom={pile.bottom}, top={pile.top}, count={pile.count}")

client.draw(deck.deck_id, count=result.remaining)  # empty the deck
try:
    client.draw(deck.deck_id)
except NotEnoughCardsError as exc:
    print("Empty deck raises NotEnoughCardsError as expected:", exc)

print("SDK smoke check passed")
