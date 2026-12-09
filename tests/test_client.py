"""SDK client tests. HTTP is mocked, so these never call the real API.

The mocked responses are copied from what the real API returned.
"""

from unittest.mock import MagicMock

import pytest

from deckofcards_sdk import (
    APIError,
    DeckNotFoundError,
    DeckOfCardsClient,
    NotEnoughCardsError,
)


def fake_response(status_code: int, body: dict) -> MagicMock:
    response = MagicMock()
    response.status_code = status_code
    response.ok = status_code < 400
    response.json.return_value = body
    return response


@pytest.fixture
def client():
    sdk = DeckOfCardsClient()
    sdk.session = MagicMock()
    sdk.no_retry_session = sdk.session
    return sdk


def test_new_shuffled_deck(client):
    client.session.get.return_value = fake_response(
        200, {"success": True, "deck_id": "abc123", "remaining": 52, "shuffled": True}
    )
    deck = client.new_shuffled_deck()

    assert deck.deck_id == "abc123"
    assert deck.remaining == 52
    url = client.session.get.call_args.args[0]
    assert url.endswith("/deck/new/shuffle/")


def test_draw_returns_cards(client):
    client.session.get.return_value = fake_response(200, {
        "success": True, "deck_id": "abc123", "remaining": 51,
        "cards": [{"code": "KH", "value": "KING", "suit": "HEARTS", "image": "x.png"}],
    })
    result = client.draw("abc123")

    assert result.remaining == 51
    assert result.cards[0].code == "KH"
    assert result.cards[0].is_king


def test_add_to_pile_returns_pile_count(client):
    client.session.get.return_value = fake_response(200, {
        "success": True, "deck_id": "abc123", "remaining": 49,
        "piles": {"pile_1": {"remaining": 3}},
    })
    assert client.add_to_pile("abc123", "pile_1", []) == 3


def test_list_pile_keeps_bottom_to_top_order(client):
    client.session.get.return_value = fake_response(200, {
        "success": True, "deck_id": "abc123", "remaining": 49,
        "piles": {"pile_1": {"remaining": 2, "cards": [
            {"code": "2D", "value": "2", "suit": "DIAMONDS"},
            {"code": "KD", "value": "KING", "suit": "DIAMONDS"},
        ]}},
    })
    pile = client.list_pile("abc123", "pile_1")

    assert pile.bottom.code == "2D"
    assert pile.top.code == "KD"
    assert pile.count == 2


def test_unknown_deck_raises_deck_not_found(client):
    client.session.get.return_value = fake_response(
        404, {"success": False, "error": "Deck ID does not exist."}
    )
    with pytest.raises(DeckNotFoundError):
        client.draw("doesnotexist")


def test_empty_deck_raises_not_enough_cards(client):
    # The real API returns HTTP 200 with success=false here.
    client.session.get.return_value = fake_response(200, {
        "success": False, "deck_id": "abc123", "cards": [], "remaining": 0,
        "error": "Not enough cards remaining to draw 1 additional",
    })
    with pytest.raises(NotEnoughCardsError):
        client.draw("abc123")


def test_other_failures_raise_api_error(client):
    client.session.get.return_value = fake_response(500, {"success": False})
    with pytest.raises(APIError):
        client.new_shuffled_deck()


def test_draw_is_not_retried():
    """Draws change the deck, so they must go through the session with no retries."""
    sdk = DeckOfCardsClient()
    sdk.session = MagicMock()
    sdk.no_retry_session = MagicMock()
    sdk.no_retry_session.get.return_value = fake_response(
        200,
        {
            "success": True,
            "remaining": 51,
            "cards": [{"code": "KH", "value": "KING", "suit": "HEARTS"}],
        },
    )

    sdk.draw("abc123")

    sdk.no_retry_session.get.assert_called_once()
    sdk.session.get.assert_not_called()
