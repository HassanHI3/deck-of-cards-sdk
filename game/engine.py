"""The game loop: draw a card, ask the rules what to do, discard it.

The engine has no card rules of its own. It asks rules.decide() about
every card, so changing the game means changing rules.py, not this file.
"""

from dataclasses import dataclass, field

from deckofcards_sdk import Card, DeckOfCardsClient

from .game_log import GameLog
from .rules import RULES, Action, Rule, decide


@dataclass
class GameResult:
    deck_id: str
    pile_names: list[str] = field(default_factory=list)
    # How many cards the engine put on each pile (checked against the API later).
    pile_counts: dict[str, int] = field(default_factory=dict)


class Game:
    def __init__(self, client: DeckOfCardsClient, log: GameLog, rules: list[Rule] = RULES):
        self.client = client
        self.log = log
        self.rules = rules
        self.result: GameResult | None = None

    def play(self) -> GameResult:
        deck = self.client.new_shuffled_deck()
        self.result = GameResult(deck_id=deck.deck_id)
        self.log.event("NEW_DECK", deck_id=deck.deck_id, deck_remaining=deck.remaining)

        remaining = deck.remaining
        while remaining > 0:
            # 1. Take the top card from the deck.
            draw = self.client.draw(deck.deck_id, count=1)
            card = draw.cards[0]
            remaining = draw.remaining
            self.log.event("DRAW", card=card.code, deck_remaining=remaining)

            # 2. Ask the rules what to do with it.
            action, rule_name = decide(card, self.rules)

            # 3. Start a new pile if needed. If the current pile is still
            #    empty (e.g. a King is the very first card) we reuse it.
            if not self.result.pile_names:
                self._start_new_pile(reason="first card")
            elif action is Action.START_NEW_PILE and self._current_count() > 0:
                self._start_new_pile(reason=rule_name)

            # 4. Put the card face down on the current pile.
            self._discard(card, action, rule_name)

        self.log.event("DECK_EMPTY", piles=len(self.result.pile_names))
        return self.result

    # ---- Helpers ---------------------------------------------------------

    @property
    def current_pile(self) -> str:
        return self.result.pile_names[-1]

    def _current_count(self) -> int:
        return self.result.pile_counts[self.current_pile]

    def _start_new_pile(self, reason: str) -> None:
        name = f"pile_{len(self.result.pile_names) + 1}"
        self.result.pile_names.append(name)
        self.result.pile_counts[name] = 0
        self.log.event("NEW_PILE", pile=name, reason=reason)

    def _discard(self, card: Card, action: Action, rule_name: str) -> None:
        pile = self.current_pile
        api_count = self.client.add_to_pile(self.result.deck_id, pile, [card])
        self.result.pile_counts[pile] += 1

        self.log.event(
            "DISCARD",
            card=card.code,
            pile=pile,
            face_down=True,
            pile_count=api_count,
            action=action.value,
            rule=rule_name,
        )

        # The API silently ignores bad adds, so double-check its count.
        if api_count != self.result.pile_counts[pile]:
            self.log.event(
                "WARNING",
                message="pile count mismatch",
                pile=pile,
                expected=self.result.pile_counts[pile],
                api=api_count,
            )
