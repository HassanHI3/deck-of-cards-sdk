from game.rules import RULES, Action, Rule, decide
from tests.fake_client import make_card


def test_king_starts_a_new_pile():
    action, rule_name = decide(make_card("KH"))
    assert action is Action.START_NEW_PILE
    assert rule_name == "King starts a new pile"


def test_other_cards_are_discarded():
    for code in ["AS", "2H", "0D", "JC", "QS"]:
        action, _ = decide(make_card(code))
        assert action is Action.DISCARD, code


def test_first_matching_rule_wins():
    rules = [
        Rule("Queens discard", when=lambda c: c.value == "QUEEN", action=Action.DISCARD),
        Rule("Any face card new pile", when=lambda c: c.value in ("JACK", "QUEEN", "KING"),
             action=Action.START_NEW_PILE),
    ]
    assert decide(make_card("QH"), rules)[0] is Action.DISCARD
    assert decide(make_card("JH"), rules)[0] is Action.START_NEW_PILE


def test_default_rules_only_contain_the_king_rule():
    assert [rule.name for rule in RULES] == ["King starts a new pile"]
