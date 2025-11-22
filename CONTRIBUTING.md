# Contributing to Poker AI Bot

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/poker-ai-bot.git`
3. Create a virtual environment: `python -m venv venv`
4. Activate it: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Linux/Mac)
5. Install dependencies: `pip install -r requirements.txt`

## Development Setup

### For ML Development

```bash
pip install torch  # For ML features
```

### For Testing

```bash
pip install pytest black flake8
```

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

## How to Contribute

### 1. Bug Reports

- Use the issue tracker
- Include steps to reproduce
- Provide error messages and logs
- Specify your environment (OS, Python version)

### 2. Feature Requests

- Check existing issues first
- Describe the feature clearly
- Explain the use case
- Consider implementation complexity

### 3. Code Contributions

#### Areas for Improvement

- **Hand Evaluation**: Better poker hand ranking algorithms
- **ML Training**: Improved reward functions, training scenarios
- **Game Interfaces**: Adapters for real poker platforms
- **Strategy**: Advanced poker strategies and opponent modeling
- **Testing**: Unit tests and integration tests
- **Documentation**: Examples, tutorials, API docs

#### Code Style

- Follow PEP 8
- Use type hints
- Add docstrings for public functions
- Keep functions focused and small

#### Pull Request Process

1. Create a feature branch: `git checkout -b feature-name`
2. Make your changes
3. Add tests if applicable
4. Run tests: `python -m pytest`
5. Format code: `black .`
6. Check style: `flake8`
7. Commit with clear messages
8. Push and create a pull request

### 4. ML Model Contributions

- Share trained models (if small enough)
- Document training procedures
- Include performance metrics
- Provide training scripts

## Testing

Run tests:

```bash
python -m pytest
```

Test the bot:

```bash
python run_simulator.py
```

Test ML features:

```bash
python train_ml_agent.py  # Train model
python run_ml_bot.py      # Test ML bot
```

## Code Guidelines

### Adding New Features

1. Create an issue first to discuss
2. Keep changes focused
3. Maintain backward compatibility
4. Add documentation
5. Include examples

### ML Contributions

- Document model architecture
- Provide training instructions
- Include performance benchmarks
- Consider computational requirements

### Game Interface Adapters

- Follow the `BaseGameInterface` pattern
- Handle errors gracefully
- Add comprehensive logging
- Include usage examples

## Ethics and Legal

- **Responsible Use**: This framework is for educational and research purposes
- **Platform Compliance**: Ensure any real-platform adapters comply with terms of service
- **No Cheating**: Don't use this for unfair advantages in real money games
- **Respect Rules**: Many poker sites prohibit bots - respect their policies

## Questions?

- Open an issue for questions
- Check existing documentation
- Look at example scripts
- Review the ML guide

## Recognition

Contributors will be acknowledged in:

- README.md
- Release notes
- Documentation

Thank you for helping improve the Poker AI Bot framework!
