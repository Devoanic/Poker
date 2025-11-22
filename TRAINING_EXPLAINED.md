# How ML Training Works

This document explains how the poker bot learns to play using machine learning.

## Overview: Reinforcement Learning

The bot uses **Deep Q-Network (DQN)**, a type of reinforcement learning where:

- The agent **observes** game situations
- **Takes actions** (fold, call, bet, etc.)
- **Receives rewards** (wins = positive, losses = negative)
- **Learns** which actions lead to better outcomes

Think of it like teaching a dog tricks with treats - good actions get rewarded, bad actions get penalized.

## Training Process Step-by-Step

### 1. **Generate Training Scenario**

```
Random poker situation created:
- Random hole cards (e.g., As, Kd)
- Random board (0-5 cards)
- Random pot size, stack sizes, position
```

### 2. **Encode State to Features**

The game state is converted into numbers the neural network can understand:

```
Game State → Feature Vector (9 numbers):
[0.85, 0.12, 0.95, 0.15, 1.0, 0.0, 0.2, 0.0, 0.08]
 │      │      │      │     │    │    │    │    │
 │      │      │      │     │    │    │    │    └─ Bet/Pot ratio
 │      │      │      │     │    │    │    └─ Board cards (0-5)
 │      │      │      │     │    │    └─ Number of opponents
 │      │      │      │     │    └─ Street (preflop=0, river=0.75)
 │      │      │      │     └─ Position (BTN=1.0)
 │      │      │      └─ Pot/Stack ratio
 │      │      └─ Stack ratio
 │      └─ Pot odds
 └─ Hand strength (0-1)
```

### 3. **Neural Network Predicts Q-Values**

The network takes the features and outputs Q-values (quality scores) for each action:

```
Input: [0.85, 0.12, 0.95, ...]
         ↓
   [Neural Network]
   (3 layers, 64 neurons each)
         ↓
Output: Q-values for each action:
  [fold: -2.3, check: 0.1, call: 1.5, bet: 3.2, raise: 2.8]
                              ↑
                    Highest = best action
```

### 4. **Agent Chooses Action (Epsilon-Greedy)**

**During Training:**

- **30% chance**: Explore (random action) - to discover new strategies
- **70% chance**: Exploit (best action) - use what it learned

**After Training:**

- **100%**: Always choose best action

### 5. **Simulate Outcome & Calculate Reward**

```
Action taken: "bet $5.00"
Hand result: "win" (based on hand strength probability)
Reward: +$0.50 (proportional to pot size)
```

Reward calculation:

- **Win**: `+pot_size * 0.1` (positive reward)
- **Loss**: `-pot_size * 0.1` (negative penalty)
- **Push**: `0` (neutral)

### 6. **Store Experience in Replay Buffer**

The agent remembers what happened:

```
Transition = (
    state_features,      # What I saw
    action,              # What I did
    reward,              # What happened (+ or -)
    next_state_features, # What happened next
    done                 # Is hand over?
)
```

Stored in a "replay buffer" (memory) of up to 50,000 experiences.

### 7. **Learn from Past Experiences**

Every few steps, the agent:

1. Samples a batch of 64 random past experiences
2. Calculates what the "correct" Q-value should have been
3. Updates the neural network to make better predictions

```
Old prediction: bet = 3.2
Actual outcome: +$0.50 reward
New target: 3.2 + (0.99 * future_rewards) = 3.7
Error: 3.7 - 3.2 = 0.5
Update network to reduce error
```

### 8. **Repeat Thousands of Times**

The process repeats for many episodes (1,000+):

- Agent sees more situations
- Tries different actions
- Learns which actions work best
- Gets better over time

## Visual Flow Diagram

```
┌─────────────────┐
│ Generate Random │
│ Poker Scenario  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Encode State to │
│ Feature Vector  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐      ┌──────────────┐
│ Neural Network  │─────▶│ Q-Values:    │
│ Predicts       │      │ [fold: -2.3  │
│                 │      │  bet: +3.2] │
└────────┬────────┘      └──────┬───────┘
         │                      │
         ▼                      ▼
┌─────────────────┐      ┌──────────────┐
│ Choose Action   │      │ Epsilon-     │
│ (Explore/Exploit)│      │ Greedy:      │
│                 │      │ 30% random   │
└────────┬────────┘      │ 70% best     │
         │               └──────────────┘
         ▼
┌─────────────────┐
│ Simulate Outcome│
│ Calculate Reward│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Store in Replay │
│ Buffer          │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Sample Batch &  │
│ Update Network  │
└─────────────────┘
```

## Key Concepts

### **Q-Learning**

Q-value = Expected future reward for taking an action in a state

- High Q-value = Good action
- Low Q-value = Bad action

### **Epsilon-Greedy Exploration**

- **Epsilon (ε)**: Exploration rate (starts at 30%)
- **Decays over time**: 30% → 15% → 5% → 1%
- Early: Explore more (try random things)
- Later: Exploit more (use learned knowledge)

### **Replay Buffer**

- Stores past experiences
- Allows learning from old experiences
- Prevents "forgetting" earlier lessons
- Makes training more stable

### **Target Network**

- Separate network used for calculating targets
- Updated less frequently (every 100 steps)
- Prevents training instability

## Training Parameters

```python
RLConfig(
    learning_rate=0.001,    # How fast to learn (smaller = slower but more stable)
    gamma=0.99,             # Discount factor (how much to value future rewards)
    epsilon=0.3,            # Exploration rate (30% random)
    replay_buffer_size=50000,  # Memory size
    batch_size=64           # How many experiences to learn from at once
)
```

## What Gets Better Over Time?

1. **Action Selection**: Learns which actions work in which situations
2. **Value Estimation**: Better predicts future rewards
3. **Strategy**: Develops patterns (e.g., "bet strong hands", "fold weak hands")
4. **Adaptation**: Adjusts to different game situations

## Example Training Session

```
Episode 1:   Random action → Loss → Reward: -$0.50
Episode 2:   Random action → Win  → Reward: +$0.30
Episode 3:   Best action   → Loss → Reward: -$0.20
...
Episode 100: Best action   → Win  → Reward: +$0.80
Episode 200: Best action   → Win  → Reward: +$1.20
...
Episode 1000: Best action  → Win  → Reward: +$2.50

Agent learns: "In similar situations, betting works well!"
```

## Limitations of Current Implementation

1. **Simplified Rewards**: Real poker rewards are more complex
2. **Random Outcomes**: Doesn't actually play out hands
3. **Limited Scenarios**: Random generation may miss important situations
4. **No Opponent Modeling**: Doesn't learn about opponent tendencies

## Improving Training

1. **Better Reward Function**: Consider pot size, stack changes, tournament position
2. **Real Hand Simulation**: Actually play out hands to determine winners
3. **Self-Play**: Agent plays against itself to improve
4. **Curriculum Learning**: Start simple, add complexity gradually
5. **More Episodes**: Train for 10,000+ episodes for better performance

## Running Training

```bash
# Basic training (1000 episodes)
python train_ml_agent.py

# For better results, modify episodes:
# In train_ml_agent.py, change:
# train_agent(episodes=10000)  # More episodes = better learning
```

## Monitoring Training

Watch for:

- **Epsilon decreasing**: Agent exploring less (learning)
- **Rewards increasing**: Agent making better decisions
- **Buffer filling**: Agent has enough experiences to learn from

The agent saves the model to `trained_poker_agent.pt` when training completes!
