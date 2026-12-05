"""Simple data classes for what the API returns.

The rest of the code works with these objects instead of raw JSON
dictionaries, so a change in the API's JSON only needs fixing here.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Card:
    code: str   # e.g. "KH" = King of Hearts, "0D" = 10 of Diamonds
    value: str  # e.g. "KING", "10", "ACE"
    suit: str   # e.g. "HEARTS"
    image: str = ""

    @classmethod
    def from_api(cls, data: dict) -> "Card":
        return cls(
            code=data["code"],
            value=data["value"],
            suit=data["suit"],
            image=data.get("image", ""),
        )

    @property
    def is_king(self) -> bool:
        return self.value == "KING"

    def __str__(self) -> str:
        return f"{self.value.title()} of {self.suit.title()} ({self.code})"


@dataclass(frozen=True)
class Deck:
    deck_id: str
    remaining: int
    shuffled: bool


@dataclass(frozen=True)
class DrawResult:
    cards: list[Card]
    remaining: int  # cards still left in the deck after this draw


@dataclass
class Pile:
    name: str
    # Ordered bottom -> top. The API lists cards in the order they were
    # added, so the last card added is the top of the pile.
    cards: list[Card] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.cards)

    @property
    def top(self) -> Card | None:
        return self.cards[-1] if self.cards else None

    @property
    def bottom(self) -> Card | None:
        return self.cards[0] if self.cards else None
