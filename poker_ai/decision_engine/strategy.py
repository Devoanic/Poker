"""
Strategy orchestration for the decision engine.

The `StrategyModule` coordinates hand evaluation, opponent modeling, pot odds,
and configurable heuristics to produce actionable decisions.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from ..action_module import ActionDecision
from ..game_state import GameState
from .hand_evaluator import HandEvaluator
from .opponent_model import OpponentModel

logger = logging.getLogger(__name__)


@dataclass
class StrategyConfig:
    preflop_aggression: float = 0.6
    postflop_aggression: float = 0.5
    bluff_frequency: float = 0.2
    minimum_defense_frequency: float = 0.3


class StrategyModule:
    def __init__(
        self,
        hand_evaluator: HandEvaluator,
        opponent_model: OpponentModel,
        config: StrategyConfig | None = None,
    ) -> None:
        self._hand_evaluator = hand_evaluator
        self._opponent_model = opponent_model
        self._config = config or StrategyConfig()

    def decide(self, state: GameState) -> ActionDecision:
        logger.debug("Starting decision process for hand %s", state.hand_id)
        if state.street == "preflop":
            return self._decide_preflop(state)
        return self._decide_postflop(state)

    def _decide_preflop(self, state: GameState) -> ActionDecision:
        hero = state.players[state.hero_id]
        evaluation = self._hand_evaluator.evaluate_preflop(state.hero_hole_cards, hero.position)
        logger.debug("Preflop evaluation: %s", evaluation)

        if evaluation.strength >= 0.9:
            amount = max(state.minimum_raise, state.big_blind * 3)
            return ActionDecision(action="raise", amount=amount, rationale="Premium hand preflop.")
        if evaluation.strength >= 0.7:
            if state.current_bet <= state.big_blind * 2:
                return ActionDecision(action="raise", amount=state.big_blind * 2.5, rationale="Strong hand.")
            return ActionDecision(action="call", rationale="Strong but not premium.")
        if evaluation.strength >= 0.5:
            pot_odds = state.pot_odds(state.current_bet - hero.contribution)
            if pot_odds <= 0.25:
                return ActionDecision(action="call", rationale="Speculative hand with good odds.")
        return ActionDecision(action="fold", rationale="Insufficient hand strength preflop.")

    def _decide_postflop(self, state: GameState) -> ActionDecision:
        opponents = sum(1 for pid, p in state.players.items() if pid != state.hero_id and p.is_active)
        evaluation = self._hand_evaluator.evaluate_postflop(state, opponents=opponents)
        logger.debug("Postflop evaluation: %s", evaluation)

        if evaluation.strength >= 0.7:
            bet_size = max(state.big_blind * 3, state.pot * 0.6)
            return ActionDecision(action="bet", amount=bet_size, rationale="Strong postflop equity.")
        if evaluation.strength >= 0.55:
            return ActionDecision(action="call", rationale="Moderate equity against range.")
        bluff_chance = self._config.bluff_frequency
        if evaluation.strength <= 0.3 and bluff_chance > 0:
            return ActionDecision(action="bet", amount=state.big_blind * 2, rationale="Bluff opportunity.")
        return ActionDecision(action="check", rationale="No incentive to build pot.")


__all__ = [
    "StrategyConfig",
    "StrategyModule",
]

