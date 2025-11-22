"""
Machine Learning agent implementation using Deep Q-Network (DQN).

This is a basic ML implementation you can build upon. It uses PyTorch for
the neural network and implements a DQN algorithm for learning poker strategy.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

try:
    import torch
    import torch.nn as nn
    import torch.optim as optim
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    torch = None
    nn = None
    optim = None

from ..action_module import ActionDecision
from ..game_state import GameState
from .rl_agent import BaseRLAgent, RLConfig

logger = logging.getLogger(__name__)


class StateEncoder:
    """
    Converts GameState into a feature vector for the neural network.
    
    This extracts relevant features like:
    - Hand strength
    - Pot odds
    - Stack sizes
    - Position
    - Board texture
    etc.
    """
    
    @staticmethod
    def encode(state: GameState, hand_strength: float = 0.5) -> np.ndarray:
        """
        Convert game state to feature vector.
        
        Returns a numpy array of features normalized to [0, 1].
        """
        hero = state.players[state.hero_id]
        
        features = []
        
        # Hand strength (0-1)
        features.append(hand_strength)
        
        # Pot odds (0-1)
        call_amount = max(0, state.current_bet - hero.contribution)
        pot_odds = state.pot_odds(call_amount) if call_amount > 0 else 0.0
        features.append(pot_odds)
        
        # Stack size relative to starting (normalized)
        stack_ratio = hero.stack / max(hero.stack, 1.0)  # Prevent division by zero
        features.append(min(stack_ratio, 1.0))
        
        # Pot size relative to stack
        pot_to_stack = state.pot / max(hero.stack, 1.0)
        features.append(min(pot_to_stack, 1.0))
        
        # Position encoding (UTG=0.0, BTN=1.0)
        position_map = {"UTG": 0.0, "MP": 0.33, "CO": 0.66, "BTN": 1.0, "SB": 0.83, "BB": 0.5}
        position_val = position_map.get(hero.position, 0.5)
        features.append(position_val)
        
        # Street encoding (preflop=0.0, river=1.0)
        street_map = {"preflop": 0.0, "flop": 0.25, "turn": 0.5, "river": 0.75}
        street_val = street_map.get(state.street, 0.0)
        features.append(street_val)
        
        # Number of opponents (normalized)
        num_opponents = sum(1 for pid, p in state.players.items() if pid != state.hero_id and p.is_active)
        features.append(min(num_opponents / 9.0, 1.0))  # Max 9 opponents
        
        # Board cards count (0-5, normalized)
        board_count = len(state.community_cards)
        features.append(board_count / 5.0)
        
        # Current bet relative to pot
        bet_to_pot = state.current_bet / max(state.pot, 1.0)
        features.append(min(bet_to_pot, 1.0))
        
        return np.array(features, dtype=np.float32)


class DQNNetwork(nn.Module if TORCH_AVAILABLE else object):
    """
    Deep Q-Network: Neural network that learns Q-values for actions.
    
    Input: State features (vector)
    Output: Q-values for each possible action
    """
    
    def __init__(self, input_size: int = 9, hidden_size: int = 64, num_actions: int = 5):
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is required for ML agent. Install with: pip install torch")
        
        super().__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.fc2 = nn.Linear(hidden_size, hidden_size)
        self.fc3 = nn.Linear(hidden_size, num_actions)
        self.relu = nn.ReLU()
    
    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        return self.fc3(x)


class MLAgent(BaseRLAgent):
    """
    Machine Learning agent using Deep Q-Network (DQN).
    
    This agent learns to play poker by:
    1. Observing game states
    2. Taking actions
    3. Receiving rewards (win/loss)
    4. Updating its neural network to improve
    """
    
    def __init__(self, config: RLConfig | None = None, load_model: Optional[str] = None):
        if not TORCH_AVAILABLE:
            raise ImportError(
                "PyTorch is required for ML agent.\n"
                "Install with: pip install torch\n"
                "Or see requirements.txt for ML dependencies."
            )
        
        super().__init__(config)
        self._config = config or RLConfig()
        self._state_encoder = StateEncoder()
        
        # Neural network
        self._q_network = DQNNetwork(input_size=9, hidden_size=64, num_actions=5)
        self._target_network = DQNNetwork(input_size=9, hidden_size=64, num_actions=5)
        self._optimizer = optim.Adam(self._q_network.parameters(), lr=self._config.learning_rate)
        
        # Action mapping
        self._actions = ["fold", "check", "call", "bet", "raise"]
        self._action_to_idx = {action: i for i, action in enumerate(self._actions)}
        
        # Training state
        self._epsilon = self._config.epsilon  # Exploration rate
        self._epsilon_decay = 0.995
        self._epsilon_min = 0.01
        self._update_target_freq = 100
        self._step_count = 0
        
        if load_model:
            self.load(load_model)
        else:
            # Initialize target network with same weights
            self._target_network.load_state_dict(self._q_network.state_dict())
    
    def act(self, state: GameState, hand_strength: float = 0.5, training: bool = True) -> ActionDecision:
        """
        Choose an action using epsilon-greedy policy.
        
        During training: explores randomly with probability epsilon
        During evaluation: always chooses best action
        """
        # Encode state
        features = self._state_encoder.encode(state, hand_strength)
        state_tensor = torch.FloatTensor(features).unsqueeze(0)
        
        # Epsilon-greedy: explore or exploit
        if training and np.random.random() < self._epsilon:
            # Explore: random action
            action_idx = np.random.randint(0, len(self._actions))
            action = self._actions[action_idx]
        else:
            # Exploit: choose best action according to Q-network
            with torch.no_grad():
                q_values = self._q_network(state_tensor)
                action_idx = q_values.argmax().item()
                action = self._actions[action_idx]
        
        # Convert to ActionDecision
        # For bet/raise, use a simple bet sizing (can be improved)
        amount = None
        if action in ["bet", "raise"]:
            amount = max(state.big_blind * 2, state.pot * 0.5)
        
        return ActionDecision(
            action=action,
            amount=amount,
            rationale=f"ML agent decision (epsilon={self._epsilon:.3f})",
            metadata={"q_values": q_values.tolist() if not training else None}
        )
    
    def learn(self, transitions: List[Tuple]) -> None:
        """
        Train the neural network on a batch of transitions.
        
        Transitions should be: (state, action, reward, next_state, done)
        """
        if len(transitions) == 0:
            return
        
        # Convert transitions to tensors
        states = torch.FloatTensor([t[0] for t in transitions])
        actions = torch.LongTensor([self._action_to_idx[t[1]] for t in transitions])
        rewards = torch.FloatTensor([t[2] for t in transitions])
        next_states = torch.FloatTensor([t[3] for t in transitions])
        dones = torch.BoolTensor([t[4] for t in transitions])
        
        # Current Q-values
        q_values = self._q_network(states)
        q_value = q_values.gather(1, actions.unsqueeze(1)).squeeze(1)
        
        # Target Q-values (using target network)
        with torch.no_grad():
            next_q_values = self._target_network(next_states)
            next_q_value = next_q_values.max(1)[0]
            target_q_value = rewards + (self._config.gamma * next_q_value * ~dones)
        
        # Loss
        loss = nn.MSELoss()(q_value, target_q_value)
        
        # Optimize
        self._optimizer.zero_grad()
        loss.backward()
        self._optimizer.step()
        
        # Update epsilon (decay exploration)
        if self._epsilon > self._epsilon_min:
            self._epsilon *= self._epsilon_decay
        
        # Update target network periodically
        self._step_count += 1
        if self._step_count % self._update_target_freq == 0:
            self._target_network.load_state_dict(self._q_network.state_dict())
            logger.info(f"Updated target network (step {self._step_count})")
    
    def save(self, filepath: str) -> None:
        """Save the trained model."""
        torch.save({
            'q_network': self._q_network.state_dict(),
            'target_network': self._target_network.state_dict(),
            'optimizer': self._optimizer.state_dict(),
            'epsilon': self._epsilon,
            'step_count': self._step_count,
        }, filepath)
        logger.info(f"Saved model to {filepath}")
    
    def load(self, filepath: str) -> None:
        """Load a trained model."""
        checkpoint = torch.load(filepath)
        self._q_network.load_state_dict(checkpoint['q_network'])
        self._target_network.load_state_dict(checkpoint['target_network'])
        self._optimizer.load_state_dict(checkpoint['optimizer'])
        self._epsilon = checkpoint.get('epsilon', self._epsilon_min)
        self._step_count = checkpoint.get('step_count', 0)
        logger.info(f"Loaded model from {filepath}")


__all__ = [
    "MLAgent",
    "StateEncoder",
    "DQNNetwork",
]



