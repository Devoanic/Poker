"""
Central game state representation for the poker AI bot.

The `GameState` dataclass provides a canonical view of the current hand. It is
designed to be transport-agnostic and easily serializable for logging,
training data generation, or remote debugging.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

from .utils.card_utils import Card, parse_cards


@dataclass
class PlayerState:
    """Tracks an individual player's stack and betting information."""

    player_id: str
    stack: float
    position: str
    contribution: float = 0.0
    is_active: bool = True
    is_all_in: bool = False


@dataclass
class BettingAction:
    """Represents a historical betting action within a hand."""

    player_id: str
    street: str
    action: str
    amount: float
    pot_after_action: float


@dataclass
class GameState:
    """Canonical poker state consumed by the decision engine."""

    hand_id: str
    variant: str
    hero_id: str
    players: Dict[str, PlayerState]
    community_cards: Sequence[Card] = field(default_factory=list)
    pot: float = 0.0
    current_bet: float = 0.0
    minimum_raise: float = 0.0
    street: str = "preflop"
    betting_history: List[BettingAction] = field(default_factory=list)
    hero_hole_cards: Sequence[Card] = field(default_factory=list)
    board_cards: Sequence[Card] = field(default_factory=list)
    big_blind: float = 1.0

    def copy(self) -> "GameState":
        return GameState(
            hand_id=self.hand_id,
            variant=self.variant,
            hero_id=self.hero_id,
            players={pid: PlayerState(**vars(state)) for pid, state in self.players.items()},
            community_cards=list(self.community_cards),
            pot=self.pot,
            current_bet=self.current_bet,
            minimum_raise=self.minimum_raise,
            street=self.street,
            betting_history=list(self.betting_history),
            hero_hole_cards=list(self.hero_hole_cards),
            board_cards=list(self.board_cards),
            big_blind=self.big_blind,
        )

    def update_from_payload(self, payload: Dict) -> None:
        """
        Update the game state using a raw payload from the game interface.
        The payload schema is left intentionally flexible.
        """
        for key, value in payload.items():
            if key == "community_cards":
                self.community_cards = parse_cards(value)
            elif key == "hero_hole_cards":
                self.hero_hole_cards = parse_cards(value)
            elif key == "players":
                self._update_players(value)
            elif hasattr(self, key):
                setattr(self, key, value)

    def _update_players(self, data: Dict[str, Dict]) -> None:
        for player_id, state in data.items():
            existing = self.players.get(player_id)
            if existing:
                for key, value in state.items():
                    setattr(existing, key, value)
            else:
                self.players[player_id] = PlayerState(player_id=player_id, **state)

    # --- Utility calculations -------------------------------------------------
    def pot_odds(self, call_amount: float) -> float:
        """
        Compute pot odds given the amount required to call.
        Returns a ratio (call / (pot + call)). Zero call amount returns 0.
        """
        if call_amount <= 0:
            return 0.0
        return call_amount / (self.pot + call_amount)

    def effective_stack(self) -> float:
        """Return the effective stack size between hero and the shortest opponent."""
        hero_stack = self.players[self.hero_id].stack
        opponent_stacks = [p.stack for pid, p in self.players.items() if pid != self.hero_id and p.is_active]
        if not opponent_stacks:
            return hero_stack
        return min(hero_stack, min(opponent_stacks))

    def implied_odds(self, call_amount: float, expected_future_gain: float) -> float:
        """
        Calculate implied odds given an expectation of future winnings.
        """
        if call_amount <= 0:
            return math.inf
        return (self.pot + expected_future_gain) / call_amount

    def record_action(self, action: BettingAction) -> None:
        self.betting_history.append(action)
        self.pot = action.pot_after_action
        player = self.players[action.player_id]
        player.contribution += action.amount
        player.stack -= action.amount


# Convenience factory ---------------------------------------------------------
def from_payload(payload: Dict) -> GameState:
    """
    Create a new `GameState` from a raw payload.
    """
    players = {
        pid: PlayerState(
            player_id=pid,
            stack=data.get("stack", 0.0),
            position=data.get("position", "unknown"),
            contribution=data.get("contribution", 0.0),
            is_active=data.get("is_active", True),
            is_all_in=data.get("is_all_in", False),
        )
        for pid, data in payload.get("players", {}).items()
    }

    state = GameState(
        hand_id=payload["hand_id"],
        variant=payload.get("variant", "NLH"),
        hero_id=payload["hero_id"],
        players=players,
        community_cards=parse_cards(payload.get("community_cards", [])),
        pot=payload.get("pot", 0.0),
        current_bet=payload.get("current_bet", 0.0),
        minimum_raise=payload.get("minimum_raise", 0.0),
        street=payload.get("street", "preflop"),
        big_blind=payload.get("big_blind", 1.0),
        hero_hole_cards=parse_cards(payload.get("hero_hole_cards", [])),
        board_cards=parse_cards(payload.get("board_cards", [])),
    )
    for action in payload.get("betting_history", []):
        state.betting_history.append(BettingAction(**action))
    return state


__all__ = [
    "BettingAction",
    "GameState",
    "PlayerState",
    "from_payload",
]

