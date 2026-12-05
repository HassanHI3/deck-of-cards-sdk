"""Errors raised by the Deck of Cards SDK.

Everything inherits from DeckOfCardsError, so callers can catch one
exception type if they don't care about the detail.
"""


class DeckOfCardsError(Exception):
    """Base error for anything that goes wrong in the SDK."""


class DeckNotFoundError(DeckOfCardsError):
    """The deck ID does not exist (the API returns HTTP 404)."""


class NotEnoughCardsError(DeckOfCardsError):
    """Tried to draw more cards than are left in the deck or pile."""


class APIError(DeckOfCardsError):
    """The API replied with success=false or an unexpected HTTP status."""

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code
