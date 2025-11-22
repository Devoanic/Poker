"""
Example script to run the bot with ML agent enabled.

This demonstrates how to use the trained ML model in the bot.
"""

import logging
import time
from poker_ai.config import BotConfig
from poker_ai.decision_engine import HandEvaluator, RiskManager
from poker_ai.game_interface import LocalSimulatorInterface
from poker_ai.game_state import from_payload
from poker_ai.main import PokerBot
from poker_ai.utils.hand_display import display_cards_horizontal, evaluate_best_hand
from poker_ai.utils.logging_utils import setup_logging

# Setup logging
setup_logging(level=logging.WARNING)


def run_ml_bot_example():
    """Run the bot with ML agent (if available)."""
    print("\n" + "="*70)
    print(" " * 20 + "ML POKER BOT")
    print("="*70)
    
    # Check if ML is available
    try:
        from poker_ai.decision_engine import MLAgent
        print("✓ ML support available (PyTorch installed)")
    except ImportError:
        print("✗ ML support not available")
        print("  Install PyTorch: pip install torch")
        print("  Falling back to rule-based strategy...\n")
        return
    
    # Create config with ML enabled
    config = BotConfig(
        table_name="ml_table",
        hero_id="hero",
        variant="NLH",
        big_blind=1.0,
        use_ml=True,
        ml_model_path="trained_poker_agent.pt"  # Path to your trained model
    )
    
    # Initialize bot (will use ML if model exists, otherwise fallback)
    interface = LocalSimulatorInterface()
    
    try:
        bot = PokerBot(config, interface=interface)
        bot.start()
        print("✓ Bot initialized\n")
    except Exception as e:
        print(f"✗ Failed to initialize ML bot: {e}")
        print("  Using rule-based strategy instead...\n")
        config.use_ml = False
        bot = PokerBot(config, interface=interface)
        bot.start()
    
    # Initialize helpers
    hand_evaluator = HandEvaluator(use_simulation=True)
    risk_manager = RiskManager(starting_stack=100.0)
    
    STARTING_STACK = 100.0
    hero_stack = STARTING_STACK
    hero_contribution = 0.0
    
    # Simulate a hand
    print("[" + "="*68 + "]")
    print(" " * 25 + "PREFLOP")
    print("[" + "="*68 + "]")
    
    payload = {
        "hand_id": "ml-test-001",
        "variant": config.variant,
        "hero_id": config.hero_id,
        "big_blind": config.big_blind,
        "players": {
            config.hero_id: {
                "stack": hero_stack,
                "position": "BTN",
                "contribution": hero_contribution,
                "is_active": True,
                "is_all_in": False,
            },
            "villain": {
                "stack": 100.0,
                "position": "BB",
                "contribution": 1.0,
                "is_active": True,
                "is_all_in": False,
            },
        },
        "community_cards": [],
        "pot": 1.5,
        "current_bet": 1.0,
        "minimum_raise": 2.0,
        "street": "preflop",
        "hero_hole_cards": ["As", "Kd"],
    }
    
    state = from_payload(payload)
    
    # Display
    hand_name, _ = evaluate_best_hand(state.hero_hole_cards, state.community_cards)
    evaluation = hand_evaluator.evaluate_preflop(state.hero_hole_cards, state.players[config.hero_id].position)
    win_prob = evaluation.equity if evaluation.equity is not None else evaluation.strength
    
    print("\nHero Cards:")
    print(display_cards_horizontal(state.hero_hole_cards))
    print(f"\nBest Hand:  {hand_name}")
    print(f"Win Prob:   {win_prob*100:.1f}%")
    print(f"Pot:        ${state.pot:.2f}")
    print(f"Stack:      ${hero_stack:.2f}")
    
    # Send to bot
    interface.emit_state(state)
    time.sleep(1.0)
    
    # Get action
    action = interface.next_action(timeout=2.0)
    if action:
        print(f"\n>>> Bot Action: {action.action.upper()}", end="")
        if action.amount:
            print(f" ${action.amount:.2f}")
        else:
            print()
        if hasattr(action, 'metadata') and action.metadata:
            print(f"    (ML Decision)")
    
    print("\n" + "="*70)
    print("Hand complete!")
    print("="*70 + "\n")
    
    bot.stop()


if __name__ == "__main__":
    run_ml_bot_example()



