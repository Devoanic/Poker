"""
Game interface abstraction for the poker AI bot.

This module defines the interfaces required to communicate with an external
poker environment. The architecture assumes a push-based model where the game
environment notifies the bot of state changes and the bot responds with
actions. Concrete implementations can wrap browser automation, local simulators,
or official poker APIs.
"""

from __future__ import annotations

import abc
import logging
import queue
import threading
import time
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional

from .game_state import GameState

logger = logging.getLogger(__name__)


@dataclass
class PendingAction:
    """Encapsulates a decision produced by the decision engine."""

    hand_id: str
    action: str
    amount: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class BaseGameInterface(abc.ABC):
    """
    Abstract interface for connecting the bot to a poker environment.

    Concrete subclasses should implement transport-specific logic for receiving
    state updates and sending actions back to the game. They may also translate
    platform-specific messages into the canonical `GameState` representation.
    """

    @abc.abstractmethod
    def start(self) -> None:
        """Start listening to the poker environment."""

    @abc.abstractmethod
    def stop(self) -> None:
        """Stop listening and release resources."""

    @abc.abstractmethod
    def register_state_callback(self, callback: Callable[[GameState], None]) -> None:
        """Register a function to receive game state updates."""

    @abc.abstractmethod
    def send_action(self, action: PendingAction) -> None:
        """Send an action back to the poker platform."""


class LocalSimulatorInterface(BaseGameInterface):
    """
    Simple reference implementation that emulates asynchronous updates.

    This implementation is useful for integration testing without connecting to
    a real poker platform. It expects simulated updates to be pushed via
    `emit_state`.
    """

    def __init__(self, poll_interval: float = 0.1) -> None:
        self._state_queue: "queue.Queue[GameState]" = queue.Queue()
        self._action_queue: "queue.Queue[PendingAction]" = queue.Queue()
        self._poll_interval = poll_interval
        self._callback: Optional[Callable[[GameState], None]] = None
        self._listener_thread: Optional[threading.Thread] = None
        self._running = False

    def start(self) -> None:
        if self._running:
            logger.debug("LocalSimulatorInterface already running.")
            return

        self._running = True
        self._listener_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._listener_thread.start()
        logger.info("LocalSimulatorInterface started.")

    def stop(self) -> None:
        self._running = False
        if self._listener_thread:
            self._listener_thread.join(timeout=1.0)
        logger.info("LocalSimulatorInterface stopped.")

    def register_state_callback(self, callback: Callable[[GameState], None]) -> None:
        self._callback = callback

    def send_action(self, action: PendingAction) -> None:
        logger.debug("Enqueuing action %s", action)
        self._action_queue.put(action)

    def emit_state(self, state: GameState) -> None:
        """
        Push a new game state into the interface.

        Test harnesses can use this to simulate platform updates.
        """
        logger.debug("Emitting state update: %s", state)
        self._state_queue.put(state)

    def next_action(self, timeout: Optional[float] = None) -> Optional[PendingAction]:
        """
        Retrieve the next queued action for verification within tests.
        """
        try:
            return self._action_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def _listen_loop(self) -> None:
        while self._running:
            try:
                state = self._state_queue.get(timeout=self._poll_interval)
            except queue.Empty:
                time.sleep(self._poll_interval)
                continue

            if not self._callback:
                logger.warning("State received but no callback registered.")
                continue
            try:
                logger.debug("Dispatching state to callback.")
                self._callback(state)
            except Exception:  # pragma: no cover - guardrails
                logger.exception("State callback raised an exception.")


__all__ = [
    "BaseGameInterface",
    "LocalSimulatorInterface",
    "PendingAction",
]

