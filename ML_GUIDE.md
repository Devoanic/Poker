# Making the Poker Bot ML-Powered

This guide explains how to convert the rule-based bot into a machine learning agent.

## Overview

The framework includes a **Deep Q-Network (DQN)** implementation that learns poker strategy through reinforcement learning.

## Quick Start

### 1. Install ML Dependencies

```bash
pip install torch
```

Or uncomment the ML dependencies in `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 2. Train the Agent

```bash
python train_ml_agent.py
```

This will:

- Generate random poker scenarios
- Let the agent play and learn
- Save the trained model to `trained_poker_agent.pt`

### 3. Use the Trained Agent

```python
from poker_ai.decision_engine import MLAgent
from poker_ai.main import PokerBot
from poker_ai.config import BotConfig

# Load trained agent
agent = MLAgent(load_model="trained_poker_agent.pt")

# Use in bot (you'd need to integrate this into PokerBot)
# For now, the agent can make decisions directly:
action = agent.act(game_state, hand_strength=0.7, training=False)
```

## How It Works

### Architecture

1. **State Encoder**: Converts `GameState` → feature vector

   - Hand strength
   - Pot odds
   - Stack sizes
   - Position
   - Board texture
   - etc.

2. **Neural Network**: Deep Q-Network (DQN)

   - Input: State features (9 dimensions)
   - Hidden layers: 64 neurons each
   - Output: Q-values for 5 actions (fold, check, call, bet, raise)

3. **Learning Process**:
   - Agent observes state
   - Chooses action (epsilon-greedy: explore or exploit)
   - Receives reward (win/loss)
   - Updates network to maximize future rewards

### Training Process

```
For each episode:
  1. Generate random poker scenario
  2. Agent observes state
  3. Agent chooses action
  4. Simulate outcome (win/loss)
  5. Calculate reward
  6. Store transition (state, action, reward, next_state)
  7. Sample batch from replay buffer
  8. Update neural network
  9. Decay exploration rate (epsilon)
```

## Customization

### Improve State Encoding

Edit `StateEncoder.encode()` in `ml_agent.py` to add more features:

- Opponent statistics
- Betting history patterns
- Hand equity vs ranges
- Stack depth considerations

### Better Reward Function

Edit `calculate_reward()` in `train_ml_agent.py`:

- Consider pot size
- Penalize bad decisions more
- Reward good bluffs
- Account for stack changes

### Hyperparameters

Tune in `RLConfig`:

- `learning_rate`: How fast to learn (default: 0.001)
- `gamma`: Discount factor for future rewards (default: 0.99)
- `epsilon`: Exploration rate (default: 0.1)
- `batch_size`: Training batch size (default: 64)

### Network Architecture

Modify `DQNNetwork` in `ml_agent.py`:

- Add more layers
- Change hidden layer sizes
- Add dropout for regularization
- Try different activation functions

## Integration with Existing Bot

To use ML agent instead of rule-based strategy:

```python
from poker_ai.decision_engine import MLAgent, HandEvaluator
from poker_ai.main import PokerBot

# Create ML agent
ml_agent = MLAgent(load_model="trained_poker_agent.pt")
hand_evaluator = HandEvaluator()

# Modify PokerBot to use ML agent
# (You'd need to update PokerBot._strategy.decide() to call ml_agent.act())
```

## Advanced: Supervised Learning Alternative

Instead of reinforcement learning, you could:

1. **Collect training data** from expert play or solvers
2. **Train a classifier** to predict best actions
3. **Use the model** for decision making

Example:

```python
# Collect (state, best_action) pairs from expert play
training_data = [
    (state_features_1, "raise"),
    (state_features_2, "fold"),
    ...
]

# Train classifier
from sklearn.ensemble import RandomForestClassifier
model = RandomForestClassifier()
model.fit(states, actions)

# Use for decisions
action = model.predict(state_features)
```

## Tips for Better Performance

1. **More Training**: Train for 10,000+ episodes
2. **Better Simulation**: Use proper poker hand evaluation
3. **Curriculum Learning**: Start with simple scenarios, add complexity
4. **Self-Play**: Let agent play against itself
5. **Transfer Learning**: Pre-train on solved scenarios
6. **Ensemble**: Combine multiple models

## Current Limitations

- Simplified reward function
- Basic state encoding
- No opponent modeling in ML
- Limited training scenarios
- No hand outcome simulation

## Next Steps

1. Improve state encoding with more features
2. Implement proper hand outcome simulation
3. Add opponent modeling to state features
4. Train on real hand histories
5. Implement more advanced RL algorithms (PPO, A3C, etc.)

## Resources

- [Deep Q-Learning Paper](https://arxiv.org/abs/1312.5602)
- [OpenAI Gym](https://gym.openai.com/) - For poker environments
- [PyTorch Tutorials](https://pytorch.org/tutorials/)
- [Libratus Paper](https://www.cs.cmu.edu/~noamb/papers/17-IJCAI-Libratus.pdf) - Advanced poker AI


