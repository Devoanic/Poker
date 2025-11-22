"""
Quick start example - minimal poker bot simulation.

This is the simplest way to run the bot in a local simulator.
"""

from poker_ai.config import BotConfig
from poker_ai.game_interface import LocalSimulatorInterface
from poker_ai.game_state import from_payload
from poker_ai.main import PokerBot
from poker_ai.utils.logging_utils import setup_logging

# Setup
setup_logging()

# Create bot
config = BotConfig(hero_id="hero", big_blind=1.0)
interface = LocalSimulatorInterface()
bot = PokerBot(config, interface=interface)
bot.start()

# Simulate a preflop decision
state = from_payload({
    "hand_id": "test-001",
    "variant": "NLH",
    "hero_id": "hero",
    "big_blind": 1.0,
    "players": {
        "hero": {"stack": 100.0, "position": "BTN", "contribution": 0.0},
        "villain": {"stack": 100.0, "position": "BB", "contribution": 1.0},
    },
    "pot": 1.5,
    "current_bet": 1.0,
    "minimum_raise": 2.0,
    "street": "preflop",
    "hero_hole_cards": ["As", "Kd"],
})

# Send state to bot
interface.emit_state(state)

# Wait for action
import time
time.sleep(1.0)
action = interface.next_action(timeout=2.0)

if action:
    print(f"Bot decided: {action.action}")
    if action.amount:
        print(f"Amount: ${action.amount:.2f}")

bot.stop()

