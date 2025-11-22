# Poker AI Bot Framework

This repository provides a modular architecture for building poker automation
and research bots. The goal is to offer a clear starting point that supports
iterative upgrades—from heuristic strategies to machine learning agents—while
remaining easy to reason about.

## Architecture

```
+------------------+
|  Game Interface  |  <- Communicates with poker platform
+------------------+
          |
          v
+------------------+
|  Game State      |  <- Tracks cards, bets, stacks, history
+------------------+
          |
          v
+------------------+
|  Decision Engine |  <- Evaluates hand + strategy modules
+------------------+
          |
          v
+------------------+
|  Action Module   |  <- Sends validated actions
+------------------+
```

### Components

- `game_interface.py`: Abstract base class and local simulator implementation.
- `game_state.py`: Canonical hand representation with pot odds utilities.
- `decision_engine/`: Hand evaluator, opponent model, strategy orchestration, RL stubs.
- `action_module.py`: Applies bet sizing guardrails and human-like pacing.
- `simulations/monte_carlo.py`: Simple equity simulator for post-flop evaluation.
- `utils/`: Card helpers and logging setup.

## Quick Start

### Running the Local Simulator

The easiest way to test the bot is using the local simulator. Two example scripts are provided:

**1. Quick Start (Minimal Example):**

```bash
python quick_start.py
```

This runs a simple preflop decision scenario.

**2. Full Hand Simulation:**

```bash
python run_simulator.py
```

This simulates a complete hand from preflop through river, showing bot decisions at each stage.

**3. Using the Module Directly:**

```bash
python -m poker_ai.main
```

Runs the basic example included in the main module.

### How the Local Simulator Works

The `LocalSimulatorInterface` allows you to:

- Create game states programmatically
- Feed them to the bot via `emit_state()`
- Retrieve bot actions via `next_action()`
- Test different scenarios without connecting to a real platform

Example:

```python
from poker_ai.config import BotConfig
from poker_ai.game_interface import LocalSimulatorInterface
from poker_ai.game_state import from_payload
from poker_ai.main import PokerBot

# Initialize bot
config = BotConfig()
interface = LocalSimulatorInterface()
bot = PokerBot(config, interface=interface)
bot.start()

# Create a game state
state = from_payload({
    "hand_id": "test-001",
    "variant": "NLH",
    "hero_id": "hero",
    "big_blind": 1.0,
    "players": {...},
    "hero_hole_cards": ["As", "Kd"],
    "street": "preflop",
    # ... other state fields
})

# Send to bot
interface.emit_state(state)

# Get bot's decision
action = interface.next_action(timeout=2.0)
print(f"Bot action: {action.action}")

bot.stop()
```

To connect to a real poker platform, implement a subclass of `BaseGameInterface` that handles platform-specific communication.

## Extending the Framework

- **Game Interface**: Implement platform adapters that authenticate, parse hand
  histories, and emit `GameState` updates.
- **Decision Engine**: Replace heuristic policies with solvers, CFR, or RL
  agents. The provided `StrategyModule` illustrates how to combine evaluations.
- **Action Module**: Add timing randomization, bet sizing sanity checks, and
  compliance logic for specific poker rooms.
- **Learning Agents**: The `decision_engine/rl_agent.py` module sketches replay
  buffers and policies. Hook into metrics/logging for offline training.

## Installation

### Basic Installation

```bash
git clone https://github.com/yourusername/poker-ai-bot.git
cd poker-ai-bot
pip install -r requirements.txt
```

### With ML Support

```bash
pip install torch  # For machine learning features
```

### Development Installation

```bash
pip install -e .  # Editable install
pip install -e .[ml,dev]  # With ML and dev dependencies
```

## Features

- ✅ **Modular Architecture**: Easy to extend and customize
- ✅ **Rule-based Strategy**: Heuristic decision making
- ✅ **Machine Learning**: Deep Q-Network (DQN) implementation
- ✅ **Risk Management**: Stack depth and bankroll protection
- ✅ **Visual Interface**: Card display and profit tracking
- ✅ **Local Simulator**: Test without real platforms
- ✅ **Extensible**: Add new strategies and interfaces

## Machine Learning

The bot includes a complete ML implementation using PyTorch:

```bash
# Train the ML agent
python train_ml_agent.py

# Run with ML enabled
python run_ml_bot.py
```

See `ML_GUIDE.md` and `TRAINING_EXPLAINED.md` for detailed ML documentation.

## Project Structure

```
poker_ai/
├── decision_engine/     # Core AI logic
│   ├── hand_evaluator.py
│   ├── ml_agent.py     # ML implementation
│   ├── strategy.py     # Rule-based strategy
│   └── risk_manager.py # Risk management
├── utils/              # Utilities
├── simulations/        # Monte Carlo simulations
├── game_interface.py   # Game communication
├── game_state.py      # State representation
└── main.py            # Main bot class

Scripts:
├── run_simulator.py    # Test the bot
├── train_ml_agent.py   # Train ML model
└── run_ml_bot.py      # Run with ML
```

## Contributing

We welcome contributions! See `CONTRIBUTING.md` for guidelines.

Areas for improvement:

- Better hand evaluation algorithms
- Real poker platform adapters
- Advanced ML training techniques
- More sophisticated strategies
- Unit tests and documentation

## Ethics & Compliance

⚠️ **Important**: Many poker sites prohibit automated play. This framework is for:

- Educational purposes
- Research and development
- Private games with permission
- Algorithm development and testing

Always respect platform terms of service and local laws. Use responsibly.
