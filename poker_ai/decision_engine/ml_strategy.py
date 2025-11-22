"""
ML-based strategy module that uses the ML agent for decision making.

This wraps the ML agent to work as a drop-in replacement for StrategyModule.
"""

from __future__ import annotations

import logging
from typing import Optional

from ..action_module import ActionDecision
from ..game_state import GameState
from .hand_evaluator import HandEvaluator
from .ml_agent import MLAgent, StateEncoder
from .opponent_model import OpponentModel

logger = logging.getLogger(__name__)


class MLStrategyModule:
    """
    Strategy module that uses ML agent for decision making.
    
    Falls back to rule-based strategy if ML agent is not available or fails.
    """
    
    def __init__(
        self,
        ml_agent: MLAgent,
        hand_evaluator: HandEvaluator,
        opponent_model: OpponentModel,
        fallback_to_rules: bool = True,
    ) -> None:
        self._ml_agent = ml_agent
        self._hand_evaluator = hand_evaluator
        self._opponent_model = opponent_model
        self._fallback_to_rules = fallback_to_rules
        self._use_ml = True
    
    def decide(self, state: GameState) -> ActionDecision:
        """Make decision using ML agent."""
        try:
            if not self._use_ml:
                return self._decide_rules(state)
            
            # Get hand strength for state encoding
            if state.street == "preflop":
                evaluation = self._hand_evaluator.evaluate_preflop(
                    state.hero_hole_cards,
                    state.players[state.hero_id].position
                )
            else:
                opponents = sum(
                    1 for pid, p in state.players.items()
                    if pid != state.hero_id and p.is_active
                )
                evaluation = self._hand_evaluator.evaluate_postflop(state, opponents=opponents)
            
            hand_strength = evaluation.strength
            
            # Use ML agent
            decision = self._ml_agent.act(state, hand_strength=hand_strength, training=False)
            
            # Ensure decision has proper format
            if decision.amount is None and decision.action in ["bet", "raise"]:
                # ML agent didn't specify amount, use reasonable default
                if decision.action == "bet":
                    decision.amount = max(state.big_blind * 2, state.pot * 0.5)
                else:  # raise
                    decision.amount = max(state.minimum_raise, state.current_bet * 2)
            
            return decision
            
        except Exception as e:
            logger.warning(f"ML agent failed: {e}. Falling back to rules.")
            if self._fallback_to_rules:
                return self._decide_rules(state)
            raise
    
    def _decide_rules(self, state: GameState) -> ActionDecision:
        """Fallback rule-based decision making."""
        if state.street == "preflop":
            return self._decide_preflop_rules(state)
        return self._decide_postflop_rules(state)
    
    def _decide_preflop_rules(self, state: GameState) -> ActionDecision:
        """Simple rule-based preflop decision."""
        hero = state.players[state.hero_id]
        evaluation = self._hand_evaluator.evaluate_preflop(state.hero_hole_cards, hero.position)
        
        if evaluation.strength >= 0.9:
            amount = max(state.minimum_raise, state.big_blind * 3)
            return ActionDecision(action="raise", amount=amount, rationale="Premium hand (fallback).")
        if evaluation.strength >= 0.7:
            if state.current_bet <= state.big_blind * 2:
                return ActionDecision(action="raise", amount=state.big_blind * 2.5, rationale="Strong hand (fallback).")
            return ActionDecision(action="call", rationale="Strong but not premium (fallback).")
        if evaluation.strength >= 0.5:
            pot_odds = state.pot_odds(state.current_bet - hero.contribution)
            if pot_odds <= 0.25:
                return ActionDecision(action="call", rationale="Speculative (fallback).")
        return ActionDecision(action="fold", rationale="Weak hand (fallback).")
    
    def _decide_postflop_rules(self, state: GameState) -> ActionDecision:
        """Simple rule-based postflop decision."""
        opponents = sum(1 for pid, p in state.players.items() if pid != state.hero_id and p.is_active)
        evaluation = self._hand_evaluator.evaluate_postflop(state, opponents=opponents)
        
        if evaluation.strength >= 0.7:
            bet_size = max(state.big_blind * 3, state.pot * 0.6)
            return ActionDecision(action="bet", amount=bet_size, rationale="Strong equity (fallback).")
        if evaluation.strength >= 0.55:
            return ActionDecision(action="call", rationale="Moderate equity (fallback).")
        return ActionDecision(action="check", rationale="Weak hand (fallback).")
    
    def set_ml_mode(self, use_ml: bool) -> None:
        """Enable or disable ML mode."""
        self._use_ml = use_ml
        logger.info(f"ML mode: {'enabled' if use_ml else 'disabled'}")


__all__ = [
    "MLStrategyModule",
]

