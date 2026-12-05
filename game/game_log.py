"""Records every move in the game.

Each event is written as one line of JSON to logs/game-<game_id>.jsonl,
so a run can be replayed or searched later (e.g. with grep or jq).
A short readable version is also printed to the screen.
"""

import json
from datetime import datetime, timezone
from pathlib import Path


class GameLog:
    def __init__(self, log_dir: str = "logs", echo: bool = True):
        self.game_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        self.echo = echo
        self.step = 0

        Path(log_dir).mkdir(parents=True, exist_ok=True)
        self.path = Path(log_dir) / f"game-{self.game_id}.jsonl"
        self._file = self.path.open("w", encoding="utf-8")

    def event(self, event: str, **details) -> dict:
        """Record one event, e.g. log.event("DRAW", card="KH")."""
        self.step += 1
        entry = {
            "time": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "game_id": self.game_id,
            "step": self.step,
            "event": event,
            **details,
        }
        self._file.write(json.dumps(entry) + "\n")
        self._file.flush()

        if self.echo:
            extras = "  ".join(f"{key}={value}" for key, value in details.items())
            print(f"[{self.step:03}] {event:<14} {extras}")
        return entry

    def close(self) -> None:
        self._file.close()
