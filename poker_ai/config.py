"""
Project-wide configuration defaults.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class BotConfig:
    table_name: str = "default_table"
    hero_id: str = "hero"
    variant: str = "NLH"
    big_blind: float = 1.0
    bankroll_management_factor: float = 0.02
    max_table_buyin_bb: int = 100
    use_ml: bool = False  # Use ML agent instead of rule-based strategy
    ml_model_path: Optional[str] = None  # Path to trained ML model


__all__ = [
    "BotConfig",
]

