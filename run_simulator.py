"""
Example script to run the poker bot in a local simulator.

This demonstrates a complete hand simulation from preflop to river,
showing how the bot makes decisions at each stage with clear profit/loss tracking.
"""

import logging
import time
from poker_ai.config import BotConfig
from poker_ai.decision_engine import HandEvaluator, RiskManager
from poker_ai.game_interface import LocalSimulatorInterface
from poker_ai.game_state import from_payload
from poker_ai.main import PokerBot
from poker_ai.utils.hand_display import display_cards_horizontal, display_cards_simple, evaluate_best_hand
from poker_ai.utils.logging_utils import setup_logging


def format_money(amount):
    """Format money with proper sign."""
    if abs(amount) < 0.01:  # Essentially zero
        return "$0.00"
    if amount >= 0:
        return f"+${amount:.2f}"
    return f"-${abs(amount):.2f}"


def simulate_hand():
    """Simulate a complete poker hand with the bot."""
    # Setup logging (reduce verbosity for cleaner output)
    setup_logging(level=logging.WARNING)
    
    # Create bot configuration
    config = BotConfig(
        table_name="simulation_table",
        hero_id="hero",
        variant="NLH",
        big_blind=1.0
    )
    
    # Initialize bot
    interface = LocalSimulatorInterface()
    bot = PokerBot(config, interface=interface)
    bot.start()
    
    # Initialize hand evaluator for win probability
    hand_evaluator = HandEvaluator(use_simulation=True)
    
    # Track hero's financial state
    STARTING_STACK = 100.0
    hero_contribution = 0.0
    hero_stack = STARTING_STACK
    
    # Initialize risk manager
    risk_manager = RiskManager(starting_stack=STARTING_STACK, risk_tolerance=0.05)
    
    print("\n" + "="*70)
    print(" " * 20 + "POKER BOT SIMULATOR")
    print("="*70)
    print(f"Starting Stack: ${STARTING_STACK:.2f}")
    print("="*70 + "\n")
    
    # Wait a moment for bot to initialize
    time.sleep(0.2)
    
    # ========== PREFLOP ==========
    print("[" + "="*68 + "]")
    print(" " * 25 + "PREFLOP")
    print("[" + "="*68 + "]")
    
    payload = {
        "hand_id": "hand-001",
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
            "villain1": {
                "stack": 100.0,
                "position": "BB",
                "contribution": 1.0,
                "is_active": True,
                "is_all_in": False,
            },
            "villain2": {
                "stack": 100.0,
                "position": "SB",
                "contribution": 0.5,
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
    current_net = hero_stack - STARTING_STACK
    
    # Evaluate hand and win probability
    hand_name, hand_rank = evaluate_best_hand(state.hero_hole_cards, state.community_cards)
    evaluation = hand_evaluator.evaluate_preflop(state.hero_hole_cards, state.players[config.hero_id].position)
    win_prob = evaluation.equity if evaluation.equity is not None else evaluation.strength
    
    print("\nHero Cards:")
    print(display_cards_horizontal(state.hero_hole_cards))
    print(f"\nBest Hand:  {hand_name}")
    print(f"Win Prob:   {win_prob*100:.1f}%")
    # Risk assessment
    risk_assessment = risk_manager.assess_risk(state)
    stack_comparison = risk_manager.get_stack_comparison(state)
    
    print(f"\nPot:        ${state.pot:.2f}")
    print(f"To Call:    ${state.current_bet:.2f}")
    print(f"Stack:      ${hero_stack:.2f} ({risk_assessment.stack_depth_bb:.1f} BB)")
    print(f"Invested:   ${hero_contribution:.2f}")
    print(f"Net:        {format_money(current_net)} ({risk_assessment.stack_change_pct*100:+.1f}%)")
    print(f"\nRisk Assessment:")
    print(f"  Risk Level:     {risk_assessment.risk_level.upper()}")
    print(f"  Effective Stack: ${risk_assessment.effective_stack:.2f}")
    print(f"  vs Opponents:    ${stack_comparison['shortest_opponent']:.2f} (shortest) | ${stack_comparison['largest_opponent']:.2f} (largest)")
    if stack_comparison['stack_advantage'] != 0:
        print(f"  Stack Advantage: {format_money(stack_comparison['stack_advantage'])} ({stack_comparison['stack_advantage_pct']:+.1f}%)")
    print(f"  Max Safe Bet:    {risk_assessment.max_safe_bet_pct*100:.0f}% of stack")
    if risk_assessment.should_avoid_allin:
        print(f"  All-in Protection: ACTIVE (avoiding all-ins)")
    
    interface.emit_state(state)
    time.sleep(0.8)
    
    action = interface.next_action(timeout=2.0)
    if action:
        action_str = action.action.upper()
        if action.amount:
            action_str += f" ${action.amount:.2f}"
            if action.action.lower() in ["bet", "raise"]:
                hero_contribution += action.amount
                hero_stack -= action.amount
            elif action.action.lower() == "call":
                call_amount = state.current_bet - hero_contribution
                hero_contribution += call_amount
                hero_stack -= call_amount
        elif action.action.lower() == "fold":
            # Already invested, no additional cost
            pass
        
        current_net = hero_stack - STARTING_STACK
        print(f"\n>>> Bot Action: {action_str}")
        print(f"    Stack: ${hero_stack:.2f} | Invested: ${hero_contribution:.2f} | Net: {format_money(current_net)}")
    print()
    
    # ========== FLOP ==========
    print("[" + "="*68 + "]")
    print(" " * 28 + "FLOP")
    print("[" + "="*68 + "]")
    
    payload["street"] = "flop"
    payload["community_cards"] = ["Ac", "7h", "2d"]
    payload["pot"] = 4.0
    payload["current_bet"] = 0.0
    payload["minimum_raise"] = 2.0
    payload["players"][config.hero_id]["contribution"] = hero_contribution
    payload["players"][config.hero_id]["stack"] = hero_stack
    payload["players"]["villain1"]["contribution"] = 2.0
    
    state = from_payload(payload)
    current_net = hero_stack - STARTING_STACK
    
    # Evaluate hand and win probability
    hand_name, hand_rank = evaluate_best_hand(state.hero_hole_cards, state.community_cards)
    opponents = sum(1 for pid, p in state.players.items() if pid != config.hero_id and p.is_active)
    evaluation = hand_evaluator.evaluate_postflop(state, opponents=opponents)
    win_prob = evaluation.equity if evaluation.equity is not None else evaluation.strength
    
    print("\nHero Cards:")
    print(display_cards_horizontal(state.hero_hole_cards))
    print("\nBoard:")
    print(display_cards_horizontal(state.community_cards))
    print(f"\nBest Hand:  {hand_name}")
    print(f"Win Prob:   {win_prob*100:.1f}%")
    # Risk assessment
    risk_assessment = risk_manager.assess_risk(state)
    stack_comparison = risk_manager.get_stack_comparison(state)
    
    print(f"\nPot:        ${state.pot:.2f}")
    print(f"To Call:    ${state.current_bet:.2f}")
    print(f"Stack:      ${hero_stack:.2f} ({risk_assessment.stack_depth_bb:.1f} BB)")
    print(f"Invested:   ${hero_contribution:.2f}")
    print(f"Net:        {format_money(current_net)} ({risk_assessment.stack_change_pct*100:+.1f}%)")
    print(f"\nRisk Assessment:")
    print(f"  Risk Level:     {risk_assessment.risk_level.upper()}")
    print(f"  Effective Stack: ${risk_assessment.effective_stack:.2f}")
    print(f"  vs Opponents:    ${stack_comparison['shortest_opponent']:.2f} (shortest) | ${stack_comparison['largest_opponent']:.2f} (largest)")
    if stack_comparison['stack_advantage'] != 0:
        print(f"  Stack Advantage: {format_money(stack_comparison['stack_advantage'])} ({stack_comparison['stack_advantage_pct']:+.1f}%)")
    print(f"  Max Safe Bet:    {risk_assessment.max_safe_bet_pct*100:.0f}% of stack")
    if risk_assessment.should_avoid_allin:
        print(f"  All-in Protection: ACTIVE (avoiding all-ins)")
    
    interface.emit_state(state)
    time.sleep(0.8)
    
    action = interface.next_action(timeout=2.0)
    if action:
        action_str = action.action.upper()
        if action.amount:
            action_str += f" ${action.amount:.2f}"
            if action.action.lower() in ["bet", "raise"]:
                hero_contribution += action.amount
                hero_stack -= action.amount
            elif action.action.lower() == "call":
                call_amount = state.current_bet - hero_contribution
                hero_contribution += call_amount
                hero_stack -= call_amount
        elif action.action.lower() == "fold":
            pass
        
        current_net = hero_stack - STARTING_STACK
        print(f"\n>>> Bot Action: {action_str}")
        print(f"    Stack: ${hero_stack:.2f} | Invested: ${hero_contribution:.2f} | Net: {format_money(current_net)}")
    print()
    
    # ========== TURN ==========
    print("[" + "="*68 + "]")
    print(" " * 28 + "TURN")
    print("[" + "="*68 + "]")
    
    payload["street"] = "turn"
    payload["community_cards"] = ["Ac", "7h", "2d", "Ks"]
    payload["pot"] = 8.0
    payload["current_bet"] = 0.0
    payload["players"][config.hero_id]["contribution"] = hero_contribution
    payload["players"][config.hero_id]["stack"] = hero_stack
    
    state = from_payload(payload)
    current_net = hero_stack - STARTING_STACK
    
    # Evaluate hand and win probability
    hand_name, hand_rank = evaluate_best_hand(state.hero_hole_cards, state.community_cards)
    opponents = sum(1 for pid, p in state.players.items() if pid != config.hero_id and p.is_active)
    evaluation = hand_evaluator.evaluate_postflop(state, opponents=opponents)
    win_prob = evaluation.equity if evaluation.equity is not None else evaluation.strength
    
    print("\nHero Cards:")
    print(display_cards_horizontal(state.hero_hole_cards))
    print("\nBoard:")
    print(display_cards_horizontal(state.community_cards))
    print(f"\nBest Hand:  {hand_name}")
    print(f"Win Prob:   {win_prob*100:.1f}%")
    # Risk assessment
    risk_assessment = risk_manager.assess_risk(state)
    stack_comparison = risk_manager.get_stack_comparison(state)
    
    print(f"\nPot:        ${state.pot:.2f}")
    print(f"To Call:    ${state.current_bet:.2f}")
    print(f"Stack:      ${hero_stack:.2f} ({risk_assessment.stack_depth_bb:.1f} BB)")
    print(f"Invested:   ${hero_contribution:.2f}")
    print(f"Net:        {format_money(current_net)} ({risk_assessment.stack_change_pct*100:+.1f}%)")
    print(f"\nRisk Assessment:")
    print(f"  Risk Level:     {risk_assessment.risk_level.upper()}")
    print(f"  Effective Stack: ${risk_assessment.effective_stack:.2f}")
    print(f"  vs Opponents:    ${stack_comparison['shortest_opponent']:.2f} (shortest) | ${stack_comparison['largest_opponent']:.2f} (largest)")
    if stack_comparison['stack_advantage'] != 0:
        print(f"  Stack Advantage: {format_money(stack_comparison['stack_advantage'])} ({stack_comparison['stack_advantage_pct']:+.1f}%)")
    print(f"  Max Safe Bet:    {risk_assessment.max_safe_bet_pct*100:.0f}% of stack")
    if risk_assessment.should_avoid_allin:
        print(f"  All-in Protection: ACTIVE (avoiding all-ins)")
    
    interface.emit_state(state)
    time.sleep(0.8)
    
    action = interface.next_action(timeout=2.0)
    if action:
        action_str = action.action.upper()
        if action.amount:
            action_str += f" ${action.amount:.2f}"
            if action.action.lower() in ["bet", "raise"]:
                hero_contribution += action.amount
                hero_stack -= action.amount
            elif action.action.lower() == "call":
                call_amount = state.current_bet - hero_contribution
                hero_contribution += call_amount
                hero_stack -= call_amount
        elif action.action.lower() == "fold":
            pass
        
        current_net = hero_stack - STARTING_STACK
        print(f"\n>>> Bot Action: {action_str}")
        print(f"    Stack: ${hero_stack:.2f} | Invested: ${hero_contribution:.2f} | Net: {format_money(current_net)}")
    print()
    
    # ========== RIVER ==========
    print("[" + "="*68 + "]")
    print(" " * 27 + "RIVER")
    print("[" + "="*68 + "]")
    
    payload["street"] = "river"
    payload["community_cards"] = ["Ac", "7h", "2d", "Ks", "Qc"]
    payload["pot"] = 12.0
    payload["current_bet"] = 0.0
    payload["players"][config.hero_id]["contribution"] = hero_contribution
    payload["players"][config.hero_id]["stack"] = hero_stack
    
    state = from_payload(payload)
    current_net = hero_stack - STARTING_STACK
    
    # Evaluate hand and win probability
    hand_name, hand_rank = evaluate_best_hand(state.hero_hole_cards, state.community_cards)
    opponents = sum(1 for pid, p in state.players.items() if pid != config.hero_id and p.is_active)
    evaluation = hand_evaluator.evaluate_postflop(state, opponents=opponents)
    win_prob = evaluation.equity if evaluation.equity is not None else evaluation.strength
    
    print("\nHero Cards:")
    print(display_cards_horizontal(state.hero_hole_cards))
    print("\nBoard:")
    print(display_cards_horizontal(state.community_cards))
    print(f"\nBest Hand:  {hand_name}")
    print(f"Win Prob:   {win_prob*100:.1f}%")
    # Risk assessment
    risk_assessment = risk_manager.assess_risk(state)
    stack_comparison = risk_manager.get_stack_comparison(state)
    
    print(f"\nPot:        ${state.pot:.2f}")
    print(f"To Call:    ${state.current_bet:.2f}")
    print(f"Stack:      ${hero_stack:.2f} ({risk_assessment.stack_depth_bb:.1f} BB)")
    print(f"Invested:   ${hero_contribution:.2f}")
    print(f"Net:        {format_money(current_net)} ({risk_assessment.stack_change_pct*100:+.1f}%)")
    print(f"\nRisk Assessment:")
    print(f"  Risk Level:     {risk_assessment.risk_level.upper()}")
    print(f"  Effective Stack: ${risk_assessment.effective_stack:.2f}")
    print(f"  vs Opponents:    ${stack_comparison['shortest_opponent']:.2f} (shortest) | ${stack_comparison['largest_opponent']:.2f} (largest)")
    if stack_comparison['stack_advantage'] != 0:
        print(f"  Stack Advantage: {format_money(stack_comparison['stack_advantage'])} ({stack_comparison['stack_advantage_pct']:+.1f}%)")
    print(f"  Max Safe Bet:    {risk_assessment.max_safe_bet_pct*100:.0f}% of stack")
    if risk_assessment.should_avoid_allin:
        print(f"  All-in Protection: ACTIVE (avoiding all-ins)")
    
    interface.emit_state(state)
    time.sleep(0.8)
    
    action = interface.next_action(timeout=2.0)
    if action:
        action_str = action.action.upper()
        if action.amount:
            action_str += f" ${action.amount:.2f}"
            if action.action.lower() in ["bet", "raise"]:
                hero_contribution += action.amount
                hero_stack -= action.amount
            elif action.action.lower() == "call":
                call_amount = state.current_bet - hero_contribution
                hero_contribution += call_amount
                hero_stack -= call_amount
        elif action.action.lower() == "fold":
            pass
        
        current_net = hero_stack - STARTING_STACK
        print(f"\n>>> Bot Action: {action_str}")
        print(f"    Stack: ${hero_stack:.2f} | Invested: ${hero_contribution:.2f} | Net: {format_money(current_net)}")
    print()
    
    # ========== FINAL SUMMARY ==========
    final_net = hero_stack - STARTING_STACK
    print("[" + "="*68 + "]")
    print(" " * 25 + "HAND SUMMARY")
    print("[" + "="*68 + "]")
    print(f"Starting Stack:  ${STARTING_STACK:.2f}")
    print(f"Final Stack:     ${hero_stack:.2f}")
    print(f"Total Invested:  ${hero_contribution:.2f}")
    print(f"Net Result:      {format_money(final_net)}")
    print("[" + "="*68 + "]\n")
    
    # Cleanup
    bot.stop()
    time.sleep(0.3)


if __name__ == "__main__":
    simulate_hand()
