"""
Entry point for the Poker AI bot framework.

This script wires together the core components:
    - Game interface (here: local simulator placeholder)
    - Shared game state storage
    - Decision engine (strategy + modeling)
    - Action module

The goal is to provide a clear example of how the framework can be executed and
extended rather than a production-ready bot.
"""

from __future__ import annotations

import logging
from typing import Optional

from .action_module import ActionDecision, ActionModule
from .config import BotConfig
from .decision_engine import HandEvaluator, OpponentModel, StrategyModule
from .game_interface import LocalSimulatorInterface
from .game_state import GameState, from_payload
from .utils.logging_utils import setup_logging

# Try to import ML components (optional)
try:
    from .decision_engine.ml_agent import MLAgent
    from .decision_engine.ml_strategy import MLStrategyModule
    ML_AVAILABLE = True
except ImportError:
    MLAgent = None
    MLStrategyModule = None
    ML_AVAILABLE = False

logger = logging.getLogger(__name__)


class PokerBot:
    def __init__(self, config: BotConfig, interface=None) -> None:
        self._config = config
        self._interface = interface or LocalSimulatorInterface()
        self._game_state: Optional[GameState] = None

        evaluator = HandEvaluator(use_simulation=True)
        opponent_model = OpponentModel()
        
        # Use ML agent if configured and available
        if config.use_ml and ML_AVAILABLE:
            try:
                ml_agent = MLAgent(load_model=config.ml_model_path) if config.ml_model_path else MLAgent()
                self._strategy = MLStrategyModule(ml_agent, evaluator, opponent_model)
                logger.info("Using ML agent for decision making")
            except Exception as e:
                logger.warning(f"Failed to initialize ML agent: {e}. Falling back to rule-based strategy.")
                self._strategy = StrategyModule(evaluator, opponent_model)
        else:
            if config.use_ml and not ML_AVAILABLE:
                logger.warning("ML requested but PyTorch not available. Using rule-based strategy.")
            self._strategy = StrategyModule(evaluator, opponent_model)
        
        self._action_module = ActionModule(self._interface)

        self._interface.register_state_callback(self._on_state_update)

    def start(self) -> None:
        logger.info("Starting PokerBot for %s", self._config.table_name)
        self._interface.start()

    def stop(self) -> None:
        logger.info("Stopping PokerBot.")
        self._interface.stop()

    # ------------------------------------------------------------------ callbacks
    def _on_state_update(self, state: GameState) -> None:
        logger.debug("Received state update for hand %s", state.hand_id)
        self._game_state = state
        decision = self._strategy.decide(state)
        self._send_action(state, decision)

    def _send_action(self, state: GameState, decision: ActionDecision) -> None:
        logger.debug("Sending decision: %s", decision)
        self._action_module.execute(state, decision)


def bootstrap(config: BotConfig) -> PokerBot:
    setup_logging()
    bot = PokerBot(config)
    bot.start()
    return bot


def example_simulation() -> None:
    """
    Run a simple simulation using the local interface.
    """
    config = BotConfig()
    bot = bootstrap(config)

    interface: LocalSimulatorInterface = bot._interface  # type: ignore[assignment]

    payload = {
        "hand_id": "hand-001",
        "variant": config.variant,
        "hero_id": config.hero_id,
        "big_blind": config.big_blind,
        "players": {
            config.hero_id: {"stack": 100.0, "position": "BTN"},
            "villain": {"stack": 100.0, "position": "BB"},
        },
        "community_cards": [],
        "pot": 1.5,
        "current_bet": 2.0,
        "minimum_raise": 4.0,
        "street": "preflop",
        "hero_hole_cards": ["As", "Kd"],
    }

    state = from_payload(payload)
    interface.emit_state(state)


if __name__ == "__main__":
    example_simulation()

