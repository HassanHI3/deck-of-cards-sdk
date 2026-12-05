"""Run the game:  python main.py

Options:
  --quiet     only print the final report (the log file is still written)
  --debug     also show every HTTP request the SDK makes
  --log-dir   where to save the JSON log (default: logs)
"""

import argparse
import logging
import sys

from deckofcards_sdk import DeckOfCardsClient, DeckOfCardsError
from game.engine import Game
from game.game_log import GameLog
from game.report import build_report, print_report


def main() -> int:
    parser = argparse.ArgumentParser(description="Deck of Cards discard-pile game")
    parser.add_argument("--quiet", action="store_true", help="only print the final report")
    parser.add_argument("--debug", action="store_true", help="show SDK HTTP requests")
    parser.add_argument("--log-dir", default="logs", help="folder for the JSON log")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
    )

    client = DeckOfCardsClient()
    log = GameLog(log_dir=args.log_dir, echo=not args.quiet)

    try:
        result = Game(client, log).play()
        piles = build_report(client, result)
        print_report(piles, result, log)
    except DeckOfCardsError as exc:
        log.event("ERROR", message=str(exc))
        print(f"Game stopped: {exc}", file=sys.stderr)
        return 1
    finally:
        log.close()

    print(f"\nFull log: {log.path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
