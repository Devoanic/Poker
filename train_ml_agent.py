"""
Example script for training the ML poker agent.

This demonstrates how to train the bot using reinforcement learning.
The agent learns by playing many hands and adjusting its strategy based on results.
"""

import logging
import random
from poker_ai.config import BotConfig
from poker_ai.decision_engine import HandEvaluator, MLAgent, RLConfig
from poker_ai.game_interface import LocalSimulatorInterface
from poker_ai.game_state import from_payload
from poker_ai.utils.logging_utils import setup_logging

# Setup
setup_logging(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_random_hand():
    """Generate a random poker hand scenario for training."""
    ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "T", "J", "Q", "K", "A"]
    suits = ["s", "h", "d", "c"]
    
    # Random hole cards
    hero_cards = [
        f"{random.choice(ranks)}{random.choice(suits)}",
        f"{random.choice(ranks)}{random.choice(suits)}"
    ]
    
    # Random board (0-5 cards)
    board_size = random.randint(0, 5)
    board = [f"{random.choice(ranks)}{random.choice(suits)}" for _ in range(board_size)]
    
    street_map = {0: "preflop", 3: "flop", 4: "turn", 5: "river"}
    street = street_map.get(board_size, "preflop")
    
    return {
        "hand_id": f"train-{random.randint(1000, 9999)}",
        "variant": "NLH",
        "hero_id": "hero",
        "big_blind": 1.0,
        "players": {
            "hero": {
                "stack": 100.0,
                "position": random.choice(["UTG", "MP", "CO", "BTN", "SB", "BB"]),
                "contribution": random.uniform(0, 5),
                "is_active": True,
            },
            "villain": {
                "stack": 100.0,
                "position": "BB",
                "contribution": random.uniform(0, 5),
                "is_active": True,
            },
        },
        "community_cards": board,
        "pot": random.uniform(1.5, 20.0),
        "current_bet": random.uniform(0, 10.0),
        "minimum_raise": 2.0,
        "street": street,
        "hero_hole_cards": hero_cards,
    }


def calculate_reward(state, action, next_state, hand_result):
    """
    Calculate reward for the ML agent.
    
    This is a simplified reward function. In practice, you'd want to:
    - Reward winning hands
    - Penalize losing hands
    - Consider pot size
    - Consider stack changes
    """
    if hand_result == "win":
        return state.pot * 0.1  # Reward proportional to pot
    elif hand_result == "loss":
        return -state.pot * 0.1  # Penalty proportional to pot
    else:
        return 0.0  # Push or incomplete hand


def train_agent(episodes: int = 1000):
    """Train the ML agent on random poker scenarios."""
    logger.info("Initializing ML Agent...")
    
    try:
        agent = MLAgent(config=RLConfig(learning_rate=0.001, epsilon=0.3))
    except ImportError:
        logger.error(
            "PyTorch not installed!\n"
            "Install with: pip install torch\n"
            "Or uncomment torch in requirements.txt and run: pip install -r requirements.txt"
        )
        return
    
    hand_evaluator = HandEvaluator(use_simulation=True)
    
    logger.info(f"Training for {episodes} episodes...")
    
    for episode in range(episodes):
        # Generate random scenario
        payload = generate_random_hand()
        state = from_payload(payload)
        
        # Get hand strength for state encoding
        if state.street == "preflop":
            evaluation = hand_evaluator.evaluate_preflop(
                state.hero_hole_cards,
                state.players[state.hero_id].position
            )
        else:
            opponents = sum(1 for pid, p in state.players.items() if pid != state.hero_id and p.is_active)
            evaluation = hand_evaluator.evaluate_postflop(state, opponents=opponents)
        
        hand_strength = evaluation.strength
        
        # Agent chooses action
        action_decision = agent.act(state, hand_strength=hand_strength, training=True)
        
        # Simulate outcome (simplified - in real training, play out the hand)
        # For demo, randomly determine win/loss based on hand strength
        win_prob = hand_strength
        hand_result = "win" if random.random() < win_prob else "loss"
        reward = calculate_reward(state, action_decision.action, state, hand_result)
        
        # Create next state (simplified)
        next_state = state.copy()
        
        # Store transition for learning
        state_features = agent._state_encoder.encode(state, hand_strength)
        next_state_features = agent._state_encoder.encode(next_state, hand_strength)
        
        transition = (
            state_features,
            action_decision.action,
            reward,
            next_state_features,
            False  # done flag
        )
        agent.store_transition(transition)
        
        # Learn from stored transitions
        if len(agent._replay._buffer) >= agent._config.batch_size:
            batch = agent._replay.sample(agent._config.batch_size)
            agent.learn(batch)
        
        # Log progress
        if (episode + 1) % 100 == 0:
            logger.info(
                f"Episode {episode + 1}/{episodes} | "
                f"Epsilon: {agent._epsilon:.3f} | "
                f"Buffer: {len(agent._replay._buffer)}"
            )
    
    # Save trained model
    model_path = "trained_poker_agent.pt"
    agent.save(model_path)
    logger.info(f"Training complete! Model saved to {model_path}")
    
    return agent


if __name__ == "__main__":
    print("="*60)
    print("ML Poker Agent Training")
    print("="*60)
    print("\nThis will train a neural network to play poker.")
    print("Note: This is a simplified example. Real training requires:")
    print("  - Many more episodes (10,000+)")
    print("  - Proper hand outcome simulation")
    print("  - Better reward functions")
    print("  - Hyperparameter tuning\n")
    
    agent = train_agent(episodes=1000)
    
    if agent:
        print("\n" + "="*60)
        print("Training complete!")
        print("="*60)
        print(f"\nTo use the trained model:")
        print("  from poker_ai.decision_engine import MLAgent")
        print("  agent = MLAgent(load_model='trained_poker_agent.pt')")



