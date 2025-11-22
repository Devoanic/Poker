"""
Risk management module for the poker bot.

This module handles:
- Stack depth analysis (short stack vs deep stack play)
- Bankroll risk assessment
- Comparison to opponents' stacks
- All-in protection and risk thresholds
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

from ..game_state import GameState


@dataclass
class RiskAssessment:
    """Risk metrics for the current situation."""
    
    hero_stack: float
    starting_stack: float
    stack_change_pct: float  # Percentage change from start
    effective_stack: float
    shortest_opponent_stack: float
    largest_opponent_stack: float
    stack_depth_bb: float  # Stack in big blinds
    risk_level: str  # "low", "medium", "high", "critical"
    max_safe_bet_pct: float  # Max percentage of stack to risk in one bet
    should_avoid_allin: bool


class RiskManager:
    """
    Manages risk assessment and provides recommendations for safe play.
    """
    
    def __init__(
        self,
        starting_stack: float,
        risk_tolerance: float = 0.05,  # 5% max risk per hand
        critical_stack_pct: float = 0.3,  # 30% of starting = critical
    ) -> None:
        self._starting_stack = starting_stack
        self._risk_tolerance = risk_tolerance
        self._critical_stack_pct = critical_stack_pct
    
    def assess_risk(self, state: GameState) -> RiskAssessment:
        """
        Assess current risk level based on stack sizes and position.
        """
        hero = state.players[state.hero_id]
        hero_stack = hero.stack
        
        # Calculate stack change
        stack_change_pct = (hero_stack - self._starting_stack) / self._starting_stack
        
        # Get opponent stacks
        opponent_stacks = [
            p.stack for pid, p in state.players.items()
            if pid != state.hero_id and p.is_active
        ]
        
        shortest_opponent = min(opponent_stacks) if opponent_stacks else hero_stack
        largest_opponent = max(opponent_stacks) if opponent_stacks else hero_stack
        effective_stack = min(hero_stack, shortest_opponent)
        
        # Stack depth in big blinds
        stack_depth_bb = hero_stack / state.big_blind if state.big_blind > 0 else 0
        
        # Determine risk level
        stack_ratio = hero_stack / self._starting_stack
        if stack_ratio <= self._critical_stack_pct:
            risk_level = "critical"
            max_safe_bet_pct = 0.1  # Only 10% of stack
            should_avoid_allin = True
        elif stack_ratio <= 0.5:
            risk_level = "high"
            max_safe_bet_pct = 0.2  # 20% of stack
            should_avoid_allin = True
        elif stack_ratio <= 0.7:
            risk_level = "medium"
            max_safe_bet_pct = 0.3  # 30% of stack
            should_avoid_allin = stack_depth_bb < 20  # Avoid all-in if < 20BB
        else:
            risk_level = "low"
            max_safe_bet_pct = 0.5  # 50% of stack
            should_avoid_allin = stack_depth_bb < 10  # Avoid all-in if < 10BB
        
        return RiskAssessment(
            hero_stack=hero_stack,
            starting_stack=self._starting_stack,
            stack_change_pct=stack_change_pct,
            effective_stack=effective_stack,
            shortest_opponent_stack=shortest_opponent,
            largest_opponent_stack=largest_opponent,
            stack_depth_bb=stack_depth_bb,
            risk_level=risk_level,
            max_safe_bet_pct=max_safe_bet_pct,
            should_avoid_allin=should_avoid_allin,
        )
    
    def is_bet_safe(self, bet_amount: float, state: GameState) -> tuple[bool, str]:
        """
        Check if a bet amount is safe given current risk assessment.
        Returns (is_safe, reason)
        """
        assessment = self.assess_risk(state)
        hero = state.players[state.hero_id]
        
        # Check if bet exceeds stack
        if bet_amount > hero.stack:
            return False, f"Bet ${bet_amount:.2f} exceeds stack ${hero.stack:.2f}"
        
        # Check if bet is too large percentage of stack
        bet_pct = bet_amount / hero.stack if hero.stack > 0 else 1.0
        if bet_pct > assessment.max_safe_bet_pct:
            return False, f"Bet {bet_pct*100:.1f}% of stack exceeds safe limit {assessment.max_safe_bet_pct*100:.1f}%"
        
        # Check all-in protection
        if assessment.should_avoid_allin and bet_amount >= hero.stack * 0.95:
            return False, f"Risk level {assessment.risk_level}: avoiding all-in"
        
        # Check if we're risking too much compared to starting stack
        total_at_risk = hero.contribution + bet_amount
        if total_at_risk > self._starting_stack * self._risk_tolerance:
            return False, f"Total risk ${total_at_risk:.2f} exceeds tolerance {self._risk_tolerance*100:.1f}%"
        
        return True, "Safe"
    
    def get_stack_comparison(self, state: GameState) -> Dict[str, float]:
        """
        Get comparison metrics between hero and opponents.
        """
        hero = state.players[state.hero_id]
        opponent_stacks = [
            p.stack for pid, p in state.players.items()
            if pid != state.hero_id and p.is_active
        ]
        
        if not opponent_stacks:
            return {
                "hero_stack": hero.stack,
                "avg_opponent": hero.stack,
                "shortest_opponent": hero.stack,
                "largest_opponent": hero.stack,
                "stack_advantage": 0.0,
            }
        
        avg_opponent = sum(opponent_stacks) / len(opponent_stacks)
        shortest = min(opponent_stacks)
        largest = max(opponent_stacks)
        
        return {
            "hero_stack": hero.stack,
            "avg_opponent": avg_opponent,
            "shortest_opponent": shortest,
            "largest_opponent": largest,
            "stack_advantage": hero.stack - avg_opponent,
            "stack_advantage_pct": ((hero.stack - avg_opponent) / avg_opponent * 100) if avg_opponent > 0 else 0,
        }


__all__ = [
    "RiskAssessment",
    "RiskManager",
]

