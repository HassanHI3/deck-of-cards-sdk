"""A pretend Deck of Cards API that runs in memory.

It has the same methods as DeckOfCardsClient, so the game can't tell the
difference. Tests pass in the exact card order they want, which makes
every test predictable and fast (no internet needed).
"""

from deckofcards_sdk import Card, Deck, DrawResult, Pile

VALUES = {"A": "ACE", "K": "KING", "Q": "QUEEN", "J": "JACK", "0": "10"}
SUITS = {"S": "SPADES", "H": "HEARTS", "D": "DIAMONDS", "C": "CLUBS"}


def make_card(code: str) -> Card:
    """Build a Card from a code like "KH" (King of Hearts) or "0D" (10 of Diamonds)."""
    value = VALUES.get(code[0], code[0])
    return Card(code=code, value=value, suit=SUITS[code[1]])


def full_deck() -> list[str]:
    """All 52 card codes, unshuffled."""
    return [value + suit for value in "A234567890JQK" for suit in "SHDC"]


class FakeClient:
    def __init__(self, cards: list[str] | None = None):
        codes = cards if cards is not None else full_deck()
        self.deck = [make_card(code) for code in codes]
        self.piles: dict[str, list[Card]] = {}

    def new_shuffled_deck(self, deck_count: int = 1) -> Deck:
        return Deck(deck_id="fake-deck", remaining=len(self.deck), shuffled=True)

    def draw(self, deck_id: str, count: int = 1) -> DrawResult:
        drawn, self.deck = self.deck[:count], self.deck[count:]
        return DrawResult(cards=drawn, remaining=len(self.deck))

    def add_to_pile(self, deck_id: str, pile_name: str, cards: list[Card]) -> int:
        self.piles.setdefault(pile_name, []).extend(cards)
        return len(self.piles[pile_name])

    def list_pile(self, deck_id: str, pile_name: str) -> Pile:
        return Pile(name=pile_name, cards=list(self.piles.get(pile_name, [])))
