"""
Monte Carlo simulation utilities.

This module provides a lightweight equity simulator based on random sampling.
It is intentionally simple and can be replaced with a faster C++ backend or
specialized libraries as performance requirements increase.
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass
from typing import Iterable, List, Sequence

from ..utils.card_utils import Card, parse_cards


DECK = [Card(rank, suit) for rank in "23456789TJQKA" for suit in "shdc"]


@dataclass
class EquitySimulationConfig:
    hero_cards: Sequence[Card]
    board_cards: Sequence[Card]
    opponent_count: int
    trials: int = 10_000


def simulate_equity(config: EquitySimulationConfig) -> float:
    """
    Basic Monte Carlo simulation that estimates hero equity against random ranges.
    """
    available_cards = [card for card in DECK if card not in config.hero_cards and card not in config.board_cards]
    wins = 0
    trials = 0

    for _ in range(config.trials):
        deck = available_cards[:]
        random.shuffle(deck)
        opponents = [deck[i : i + 2] for i in range(0, 2 * config.opponent_count, 2)]
        remaining = deck[2 * config.opponent_count :]

        board = list(config.board_cards)
        if len(board) < 5:
            board += remaining[: 5 - len(board)]

        hero_score = evaluate_hand(list(config.hero_cards) + board)
        opponent_scores = [evaluate_hand(hand + board) for hand in opponents]

        if hero_score > max(opponent_scores, default=0):
            wins += 1
        trials += 1

    return wins / trials if trials else 0.0


def evaluate_hand(cards: List[Card]) -> int:
    """
    Placeholder for a hand evaluator.

    This function currently uses a naive ranking that counts the sum of card
    values. Replace with a proper poker hand evaluation algorithm for accuracy.
    """
    return sum(card.value for card in cards)


__all__ = [
    "EquitySimulationConfig",
    "evaluate_hand",
    "simulate_equity",
]



