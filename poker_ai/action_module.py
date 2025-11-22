"""
Action module converts strategy decisions into platform-specific actions.

The module centralizes guardrails such as minimum/maximum bet sizes, pacing
(delays), and configurable randomness for human-like behavior. It acts as the
final gateway between the decision engine and the game interface.
"""

from __future__ import annotations

import logging
import random
import time
from dataclasses import dataclass
from typing import Dict, Optional

from .game_interface import PendingAction
from .game_state import GameState

logger = logging.getLogger(__name__)


@dataclass
class ActionDecision:
    """Structured representation of a decision engine output."""

    action: str
    amount: Optional[float] = None
    rationale: Optional[str] = None
    metadata: Optional[Dict] = None


class ActionModule:
    """
    Translates high-level decisions into safe, platform-specific actions.
    """

    def __init__(
        self,
        game_interface,
        min_delay: float = 0.3,
        max_delay: float = 1.5,
        bet_sizing_tolerance: float = 0.01,
        randomize_actions: bool = True,
    ) -> None:
        self._game_interface = game_interface
        self._min_delay = min_delay
        self._max_delay = max_delay
        self._bet_sizing_tolerance = bet_sizing_tolerance
        self._randomize_actions = randomize_actions

    def execute(self, game_state: GameState, decision: ActionDecision) -> None:
        """
        Validate and execute a decision.
        """
        logger.debug("Executing decision: %s", decision)
        bounded_decision = self._apply_bet_constraints(game_state, decision)
        self._wait_before_action()

        pending = PendingAction(
            hand_id=game_state.hand_id,
            action=bounded_decision.action,
            amount=bounded_decision.amount,
            metadata=bounded_decision.metadata,
        )
        self._game_interface.send_action(pending)
        logger.info("Action sent: %s", pending)

    # --------------------------------------------------------------------- utils
    def _apply_bet_constraints(self, game_state: GameState, decision: ActionDecision) -> ActionDecision:
        action = decision.action.lower()

        if action not in {"fold", "check", "call", "raise", "bet"}:
            raise ValueError(f"Unsupported action: {decision.action}")

        amount = decision.amount
        min_bet = max(game_state.minimum_raise, game_state.current_bet)
        max_bet = game_state.players[game_state.hero_id].stack + game_state.players[game_state.hero_id].contribution

        if action in {"raise", "bet"}:
            if amount is None:
                raise ValueError("Bet or raise requires an amount.")
            bounded = max(min_bet, min(amount, max_bet))
            rounded = round(bounded, 2)
            logger.debug("Adjusted bet from %s to %s (min=%s, max=%s)", amount, rounded, min_bet, max_bet)
            return ActionDecision(
                action=decision.action,
                amount=rounded,
                rationale=decision.rationale,
                metadata=decision.metadata,
            )

        if action == "call" and amount is None:
            amount = game_state.current_bet - game_state.players[game_state.hero_id].contribution
        return ActionDecision(
            action=decision.action,
            amount=amount,
            rationale=decision.rationale,
            metadata=decision.metadata,
        )

    def _wait_before_action(self) -> None:
        if not self._randomize_actions:
            time.sleep(self._min_delay)
            return
        delay = random.uniform(self._min_delay, self._max_delay)
        logger.debug("Sleeping for %.2f seconds before action.", delay)
        time.sleep(delay)


__all__ = [
    "ActionDecision",
    "ActionModule",
]

