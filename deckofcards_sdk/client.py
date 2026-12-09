"""HTTP client for https://deckofcardsapi.com.

One method per API call. This file only talks to the API: it has no
game rules in it.
"""

import logging

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .errors import APIError, DeckNotFoundError, NotEnoughCardsError
from .models import Card, Deck, DrawResult, Pile

logger = logging.getLogger(__name__)

DEFAULT_BASE_URL = "https://deckofcardsapi.com/api"


class DeckOfCardsClient:
    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 10.0,
        retries: int = 3,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        # Retry automatically on network blips and 429/5xx responses,
        # waiting a little longer each time (0.5s, 1s, 2s...).
        retry = Retry(
            total=retries,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )
        self.session = requests.Session()
        self.session.mount("https://", HTTPAdapter(max_retries=retry))
        self.session.mount("http://", HTTPAdapter(max_retries=retry))

        # Drawing is never retried. The API uses GET for draws even though
        # they change the deck: if the server removes a card and then the
        # response is lost, a retry would draw a second card and the first
        # would never reach a pile.
        self.no_retry_session = requests.Session()

    # ---- Public methods -------------------------------------------------

    def new_shuffled_deck(self, deck_count: int = 1) -> Deck:
        data = self._get("/deck/new/shuffle/", {"deck_count": deck_count})
        return Deck(
            deck_id=data["deck_id"],
            remaining=data["remaining"],
            shuffled=data["shuffled"],
        )

    def draw(self, deck_id: str, count: int = 1) -> DrawResult:
        """Take `count` cards from the top of the deck."""
        data = self._get(f"/deck/{deck_id}/draw/", {"count": count}, retry=False)
        cards = [Card.from_api(c) for c in data["cards"]]
        return DrawResult(cards=cards, remaining=data["remaining"])

    def add_to_pile(self, deck_id: str, pile_name: str, cards: list[Card]) -> int:
        """Put cards on top of a pile (the pile is created if it's new).

        Returns how many cards are now in that pile, as reported by the API.
        Note: the API only accepts cards that have already been drawn.
        """
        codes = ",".join(card.code for card in cards)
        data = self._get(f"/deck/{deck_id}/pile/{pile_name}/add/", {"cards": codes})
        return data["piles"][pile_name]["remaining"]

    def list_pile(self, deck_id: str, pile_name: str) -> Pile:
        """Get every card in a pile, ordered bottom -> top."""
        data = self._get(f"/deck/{deck_id}/pile/{pile_name}/list/")
        pile_data = data["piles"][pile_name]
        cards = [Card.from_api(c) for c in pile_data.get("cards", [])]
        return Pile(name=pile_name, cards=cards)

    # ---- Internal helper ------------------------------------------------

    def _get(self, path: str, params: dict | None = None, retry: bool = True) -> dict:
        url = f"{self.base_url}{path}"
        logger.debug("GET %s params=%s", url, params)
        session = self.session if retry else self.no_retry_session

        try:
            response = session.get(url, params=params, timeout=self.timeout)
        except requests.RequestException as exc:
            raise APIError(f"Could not reach the API: {exc}") from exc

        if response.status_code == 404:
            raise DeckNotFoundError(f"Not found: {url}")

        try:
            data = response.json()
        except ValueError as exc:
            raise APIError(
                f"API returned invalid JSON (HTTP {response.status_code})",
                response.status_code,
            ) from exc

        # The API can return HTTP 200 but still say success=false
        # (for example when drawing from an empty deck).
        if not response.ok or not data.get("success", False):
            message = data.get("error", f"HTTP {response.status_code}")
            if "Not enough cards" in message:
                raise NotEnoughCardsError(message)
            raise APIError(message, response.status_code)

        return data
