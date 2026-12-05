import json

import pytest

from game.engine import Game
from game.game_log import GameLog
from game.report import build_report
from tests.fake_client import FakeClient


@pytest.fixture
def log(tmp_path):
    game_log = GameLog(log_dir=str(tmp_path), echo=False)
    yield game_log
    game_log.close()


def play(cards, log):
    """Play a game with a fixed card order and return (result, client)."""
    client = FakeClient(cards)
    result = Game(client, log).play()
    return result, client


def pile_codes(client, result):
    """The cards in each pile as codes, bottom -> top."""
    return [[c.code for c in client.piles[name]] for name in result.pile_names]


def test_all_52_cards_are_dealt(log):
    result, client = play(None, log)
    assert client.deck == []
    assert sum(result.pile_counts.values()) == 52


def test_king_starts_a_new_pile_with_the_king_at_the_bottom(log):
    result, client = play(["2H", "3S", "KD", "4C", "5D"], log)
    assert pile_codes(client, result) == [["2H", "3S"], ["KD", "4C", "5D"]]


def test_king_drawn_first_stays_in_pile_1(log):
    result, client = play(["KS", "2H", "3D"], log)
    assert pile_codes(client, result) == [["KS", "2H", "3D"]]


def test_two_kings_in_a_row_make_a_one_card_pile(log):
    result, client = play(["2H", "KS", "KD", "3C"], log)
    assert pile_codes(client, result) == [["2H"], ["KS"], ["KD", "3C"]]


def test_every_pile_after_the_first_starts_with_a_king(log):
    result, client = play(None, log)
    for name in result.pile_names[1:]:
        assert client.piles[name][0].value == "KING"


def test_report_shows_top_bottom_and_count(log):
    result, client = play(["2H", "3S", "KD", "4C"], log)
    piles = build_report(client, result)
    assert [(p.name, p.bottom.code, p.top.code, p.count) for p in piles] == [
        ("pile_1", "2H", "3S", 2),
        ("pile_2", "KD", "4C", 2),
    ]


def test_every_move_is_logged_as_json(log):
    play(["2H", "KD"], log)
    log.close()
    events = [json.loads(line)["event"] for line in log.path.read_text().splitlines()]
    assert events == [
        "NEW_DECK",
        "DRAW", "NEW_PILE", "DISCARD",
        "DRAW", "NEW_PILE", "DISCARD",
        "DECK_EMPTY",
    ]


def test_discards_are_logged_face_down(log):
    play(["2H", "3S"], log)
    log.close()
    entries = [json.loads(line) for line in log.path.read_text().splitlines()]
    discards = [e for e in entries if e["event"] == "DISCARD"]
    assert discards and all(e["face_down"] is True for e in discards)
