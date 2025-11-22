"""
Utility helpers for working with poker cards.

The helper functions here avoid hard dependencies on specific evaluation
libraries while making it easy to integrate third-party tools such as `treys`
or `deuces` later on.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Sequence

RANK_TO_VALUE = {
    "2": 2,
    "3": 3,
    "4": 4,
    "5": 5,
    "6": 6,
    "7": 7,
    "8": 8,
    "9": 9,
    "T": 10,
    "J": 11,
    "Q": 12,
    "K": 13,
    "A": 14,
}

SUITS = {"s", "h", "d", "c"}


@dataclass(frozen=True)
class Card:
    """Minimal representation of a playing card."""

    rank: str
    suit: str

    def __post_init__(self) -> None:
        normalized_rank = self.rank.upper()
        normalized_suit = self.suit.lower()

        if normalized_rank not in RANK_TO_VALUE:
            raise ValueError(f"Invalid card rank: {self.rank!r}")
        if normalized_suit not in SUITS:
            raise ValueError(f"Invalid card suit: {self.suit!r}")

        object.__setattr__(self, "rank", normalized_rank)
        object.__setattr__(self, "suit", normalized_suit)

    @property
    def value(self) -> int:
        return RANK_TO_VALUE[self.rank]

    def __str__(self) -> str:
        return f"{self.rank}{self.suit}"


def parse_card(card: str) -> Card:
    card = card.strip()
    if len(card) != 2:
        raise ValueError(f"Card must be two characters: {card!r}")
    return Card(rank=card[0], suit=card[1])


def parse_cards(cards: Iterable[str]) -> List[Card]:
    return [parse_card(card) for card in cards]


def cards_to_str(cards: Sequence[Card]) -> str:
    return " ".join(str(card) for card in cards)


__all__ = [
    "Card",
    "parse_card",
    "parse_cards",
    "cards_to_str",
    "RANK_TO_VALUE",
    "SUITS",
]

