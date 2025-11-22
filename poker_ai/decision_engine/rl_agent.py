"""
Reinforcement learning agent stubs.

These classes illustrate how to integrate learning agents into the decision
engine hierarchy. The focus is on orchestrating training loops and policy
evaluation rather than implementing a specific algorithm.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Iterable, Optional

import numpy as np

from ..game_state import GameState

logger = logging.getLogger(__name__)


@dataclass
class RLConfig:
    learning_rate: float = 1e-3
    gamma: float = 0.99
    epsilon: float = 0.1
    replay_buffer_size: int = 50_000
    batch_size: int = 64


class ReplayBuffer:
    def __init__(self, capacity: int) -> None:
        self._capacity = capacity
        self._buffer: list[tuple] = []

    def add(self, transition: tuple) -> None:
        if len(self._buffer) >= self._capacity:
            self._buffer.pop(0)
        self._buffer.append(transition)

    def sample(self, batch_size: int) -> list[tuple]:
        indices = np.random.choice(len(self._buffer), size=min(batch_size, len(self._buffer)), replace=False)
        return [self._buffer[i] for i in indices]


class BaseRLAgent:
    def __init__(self, config: RLConfig | None = None) -> None:
        self._config = config or RLConfig()
        self._replay = ReplayBuffer(self._config.replay_buffer_size)

    def act(self, state: GameState) -> Any:
        raise NotImplementedError

    def learn(self, transitions: Iterable[tuple]) -> None:
        raise NotImplementedError

    def store_transition(self, transition: tuple) -> None:
        self._replay.add(transition)


class RandomPolicyAgent(BaseRLAgent):
    """
    Baseline agent that chooses actions uniformly at random.
    Useful for benchmarking more advanced policies.
    """

    def act(self, state: GameState) -> str:
        import random

        actions = ["fold", "check", "call", "bet", "raise"]
        choice = random.choice(actions)
        logger.debug("RandomPolicyAgent selected action %s for hand %s", choice, state.hand_id)
        return choice

    def learn(self, transitions: Iterable[tuple]) -> None:
        logger.debug("RandomPolicyAgent does not learn from transitions.")


__all__ = [
    "BaseRLAgent",
    "RandomPolicyAgent",
    "ReplayBuffer",
    "RLConfig",
]

