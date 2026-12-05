"""End-of-game report: top card, bottom card and size of every pile.

The piles are fetched from the API (not just taken from the engine's own
notes), and the two are compared so any mismatch is reported.
"""

from deckofcards_sdk import DeckOfCardsClient, Pile

from .engine import GameResult
from .game_log import GameLog


def build_report(client: DeckOfCardsClient, result: GameResult) -> list[Pile]:
    return [client.list_pile(result.deck_id, name) for name in result.pile_names]


def print_report(piles: list[Pile], result: GameResult, log: GameLog) -> None:
    # The table already shows this on screen, so only write it to the log file.
    log.echo = False

    print()
    print(f"{'Pile':<8} {'Cards':>5}   {'Bottom':<28} {'Top':<28}")
    print("-" * 73)

    for pile in piles:
        bottom = str(pile.bottom) if pile.bottom else "-"
        top = str(pile.top) if pile.top else "-"
        print(f"{pile.name:<8} {pile.count:>5}   {bottom:<28} {top:<28}")

        log.event(
            "PILE_REPORT",
            pile=pile.name,
            count=pile.count,
            bottom=pile.bottom.code if pile.bottom else None,
            top=pile.top.code if pile.top else None,
        )

        expected = result.pile_counts.get(pile.name)
        if expected != pile.count:
            print(f"  ! {pile.name}: engine expected {expected}, API has {pile.count}")
            log.event("WARNING", message="report mismatch", pile=pile.name,
                      expected=expected, api=pile.count)

    total = sum(pile.count for pile in piles)
    print("-" * 73)
    print(f"{'Total':<8} {total:>5}   across {len(piles)} pile(s)")
    log.event("GAME_OVER", piles=len(piles), total_cards=total)
