"""
Opponent modeling utilities.

This module tracks simple aggregate statistics about opponents. The interface
is intentionally minimal so it can be swapped with more sophisticated player
modeling systems later on.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class OpponentStats:
    vpip: float = 0.0  # Voluntary Put In Pot percentage
    pfr: float = 0.0  # Preflop Raise percentage
    aggression_factor: float = 1.0
    hands_observed: int = 0
    folds_to_cbet: float = 0.0


class OpponentModel:
    def __init__(self) -> None:
        self._stats: Dict[str, OpponentStats] = {}

    def record_action(self, player_id: str, street: str, action: str) -> None:
        stats = self._stats.setdefault(player_id, OpponentStats())
        stats.hands_observed += 1
        if street == "preflop" and action.lower() == "raise":
            stats.pfr = self._recompute_stat(stats.pfr, stats.hands_observed)
        if action.lower() in {"call", "bet", "raise"}:
            stats.vpip = self._recompute_stat(stats.vpip, stats.hands_observed)

    def record_fold_to_cbet(self, player_id: str, did_fold: bool) -> None:
        stats = self._stats.setdefault(player_id, OpponentStats())
        stats.folds_to_cbet = self._recompute_stat(stats.folds_to_cbet, stats.hands_observed, did_fold)

    def get_stats(self, player_id: str) -> OpponentStats:
        return self._stats.setdefault(player_id, OpponentStats())

    def _recompute_stat(self, current: float, samples: int, event: bool = True) -> float:
        if samples <= 0:
            return current
        total = current * (samples - 1) + (1.0 if event else 0.0)
        return total / samples


__all__ = [
    "OpponentModel",
    "OpponentStats",
]

