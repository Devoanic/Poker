"""
Hand evaluation utilities for the poker decision engine.

The evaluator offers several layers of abstraction so the bot can start with
lightweight heuristics and later plug in more sophisticated equity calculators
or machine learning models. Monte Carlo simulations are delegated to the
`simulations.monte_carlo` module to avoid circular dependencies.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Iterable, List, Optional, Sequence, Tuple

from ..game_state import GameState
from ..simulations.monte_carlo import EquitySimulationConfig, simulate_equity
from ..utils.card_utils import Card, cards_to_str

logger = logging.getLogger(__name__)


PREMIUM_HANDS = {
    "AA",
    "KK",
    "QQ",
    "JJ",
    "AKs",
}

SUITED_CONNECTORS = {
    "AKs",
    "QJs",
    "JTs",
    "T9s",
    "98s",
}


@dataclass
class HandEvaluation:
    strength: float  # normalized 0-1
    label: str
    equity: Optional[float] = None
    notes: Optional[str] = None


class HandEvaluator:
    """
    Provides heuristics for pre-flop and post-flop hand evaluation.
    """

    def __init__(self, use_simulation: bool = True) -> None:
        self._use_simulation = use_simulation

    def evaluate_preflop(self, cards: Sequence[Card], position: str) -> HandEvaluation:
        key = self._hand_key(cards)
        logger.debug("Evaluating preflop hand %s from %s", key, position)

        if key in PREMIUM_HANDS:
            return HandEvaluation(strength=0.95, label="premium")
        if key in SUITED_CONNECTORS:
            return HandEvaluation(strength=0.75, label="suited_connector")
        if cards[0].rank == cards[1].rank:
            return HandEvaluation(strength=0.8, label="pocket_pair")
        if cards[0].suit == cards[1].suit:
            return HandEvaluation(strength=0.6, label="suited")

        high_card_value = max(card.value for card in cards)
        normalized = (high_card_value - 2) / (14 - 2)
        return HandEvaluation(strength=max(0.3, normalized * 0.6), label="high_card")

    def evaluate_postflop(self, state: GameState, opponents: int = 1) -> HandEvaluation:
        if not self._use_simulation:
            return HandEvaluation(strength=0.5, label="neutral")

        config = EquitySimulationConfig(
            hero_cards=state.hero_hole_cards,
            board_cards=state.community_cards,
            opponent_count=max(1, opponents),
            trials=5_000,
        )
        equity = simulate_equity(config)
        label = self._label_from_equity(equity)
        return HandEvaluation(strength=equity, label=label, equity=equity)

    def _label_from_equity(self, equity: float) -> str:
        if equity >= 0.7:
            return "strong"
        if equity >= 0.55:
            return "favorable"
        if equity >= 0.45:
            return "marginal"
        if equity >= 0.3:
            return "weak"
        return "very_weak"

    def _hand_key(self, cards: Sequence[Card]) -> str:
        if len(cards) != 2:
            raise ValueError("Preflop evaluation expects exactly two cards.")

        c1, c2 = sorted(cards, key=lambda c: c.value, reverse=True)
        suited = "s" if c1.suit == c2.suit else "o"
        if c1.rank == c2.rank:
            return f"{c1.rank}{c2.rank}"
        return f"{c1.rank}{c2.rank}{suited}"


__all__ = [
    "HandEvaluation",
    "HandEvaluator",
]

