"""Game rules: decide what happens to each card.

This is the only file you need to change to add a new rule:
  1. Write a small check function that takes a Card and returns True/False.
  2. Add a Rule to the RULES list.

Rules are checked top to bottom, and the first one that matches wins.
If no rule matches, the card is discarded onto the current pile.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Callable

from deckofcards_sdk import Card


class Action(Enum):
    DISCARD = "DISCARD"                # put the card on the current pile
    START_NEW_PILE = "START_NEW_PILE"  # start a new pile, this card at the bottom


@dataclass(frozen=True)
class Rule:
    name: str
    when: Callable[[Card], bool]
    action: Action


# ---- Checks ---------------------------------------------------------------

def is_king(card: Card) -> bool:
    return card.value == "KING"


# ---- The rules, in priority order ---------------------------------------

RULES: list[Rule] = [
    Rule("King starts a new pile", when=is_king, action=Action.START_NEW_PILE),
]


def decide(card: Card, rules: list[Rule] = RULES) -> tuple[Action, str]:
    """Return the action for this card and the name of the rule that chose it."""
    for rule in rules:
        if rule.when(card):
            return rule.action, rule.name
    return Action.DISCARD, "default: discard"
