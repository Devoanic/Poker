"""
Utilities for displaying cards visually and evaluating hand types.
"""

from __future__ import annotations

import itertools
from collections import Counter
from typing import List, Sequence, Tuple

from .card_utils import Card, RANK_TO_VALUE

# Suit symbols for display - try emojis, fallback to parentheses for Windows
import sys

def _get_suit_symbols():
    """Get suit symbols, trying emojis first, falling back to parentheses."""
    # Try emoji symbols first
    emoji_symbols = {
        "s": "♠",  # Spades
        "h": "♥",  # Hearts
        "d": "♦",  # Diamonds
        "c": "♣",  # Clubs
    }
    
    # Test if we can encode emojis (Windows often can't)
    try:
        test_str = "".join(emoji_symbols.values())
        # Try to encode to see if terminal supports it
        if sys.stdout.encoding and 'utf' in sys.stdout.encoding.lower():
            return emoji_symbols
    except:
        pass
    
    # Fallback to parentheses format for better compatibility
    return {
        "s": "(S)",  # Spades
        "h": "(H)",  # Hearts
        "d": "(D)",  # Diamonds
        "c": "(C)",  # Clubs
    }

SUIT_SYMBOLS = _get_suit_symbols()

# Color codes (for terminals that support it)
SUIT_COLORS = {
    "s": "",  # Black (default)
    "h": "",  # Red (would need color codes)
    "d": "",  # Red
    "c": "",  # Black
}


def display_card_visual(card: Card) -> str:
    """Create a visual ASCII representation of a card."""
    rank = card.rank
    suit_symbol = SUIT_SYMBOLS.get(card.suit, card.suit)
    
    # Create a simple card box
    return f"┌───┐\n│{rank:>2} │\n│ {suit_symbol} │\n│ {rank:<2}│\n└───┘"


def display_cards_horizontal(cards: Sequence[Card]) -> str:
    """Display multiple cards in simple format: rank + suit symbol."""
    if not cards:
        return ""
    
    result = []
    for card in cards:
        rank = card.rank
        suit_symbol = SUIT_SYMBOLS.get(card.suit, card.suit)
        result.append(f"{rank}{suit_symbol}")
    
    return "  ".join(result)


def display_cards_simple(cards: Sequence[Card]) -> str:
    """Simple one-line card display with suit symbols."""
    if not cards:
        return "(no cards)"
    
    result = []
    for card in cards:
        suit_symbol = SUIT_SYMBOLS.get(card.suit, card.suit)
        result.append(f"{card.rank}{suit_symbol}")
    return " ".join(result)


def evaluate_best_hand(hole_cards: Sequence[Card], board_cards: Sequence[Card]) -> Tuple[str, int]:
    """
    Evaluate the best 5-card poker hand from hole cards + board.
    Returns (hand_name, hand_rank) where hand_rank is higher for better hands.
    
    Hand rankings (higher = better):
    9 = Straight Flush
    8 = Four of a Kind
    7 = Full House
    6 = Flush
    5 = Straight
    4 = Three of a Kind
    3 = Two Pair
    2 = One Pair
    1 = High Card
    """
    all_cards = list(hole_cards) + list(board_cards)
    if len(all_cards) < 5:
        # Preflop - just return high card description
        if len(hole_cards) == 2:
            c1, c2 = hole_cards[0], hole_cards[1]
            if c1.rank == c2.rank:
                rank_name = "Ace" if c1.rank == "A" else c1.rank
                return f"Pair of {rank_name}s", 2
            if c1.suit == c2.suit:
                return f"{c1.rank}{c2.rank} Suited", 1
            return f"{c1.rank}{c2.rank} Offsuit", 1
        return "High Card", 1
    
    # Get all possible 5-card combinations
    best_rank = 0
    best_name = "High Card"
    
    for combo in itertools.combinations(all_cards, 5):
        hand_rank, hand_name = _evaluate_five_cards(list(combo))
        if hand_rank > best_rank:
            best_rank = hand_rank
            best_name = hand_name
    
    return best_name, best_rank


def _evaluate_five_cards(cards: List[Card]) -> Tuple[int, str]:
    """Evaluate a 5-card hand. Returns (rank, name)."""
    ranks = [RANK_TO_VALUE[c.rank] for c in cards]
    suits = [c.suit for c in cards]
    
    rank_counts = Counter(ranks)
    suit_counts = Counter(suits)
    
    sorted_ranks = sorted(ranks, reverse=True)
    is_flush = len(suit_counts) == 1
    is_straight = _is_straight(sorted_ranks)
    
    # Straight Flush
    if is_straight and is_flush:
        return 9, f"Straight Flush ({_rank_name(sorted_ranks[0])} high)"
    
    # Four of a Kind
    if 4 in rank_counts.values():
        quad_rank = [r for r, count in rank_counts.items() if count == 4][0]
        kicker = [r for r in ranks if r != quad_rank][0]
        return 8, f"Four {_rank_name(quad_rank)}s"
    
    # Full House
    if 3 in rank_counts.values() and 2 in rank_counts.values():
        trips = [r for r, count in rank_counts.items() if count == 3][0]
        pair = [r for r, count in rank_counts.items() if count == 2][0]
        return 7, f"Full House ({_rank_name(trips)}s over {_rank_name(pair)}s)"
    
    # Flush
    if is_flush:
        high = sorted_ranks[0]
        return 6, f"Flush ({_rank_name(high)} high)"
    
    # Straight
    if is_straight:
        return 5, f"Straight ({_rank_name(sorted_ranks[0])} high)"
    
    # Three of a Kind
    if 3 in rank_counts.values():
        trips = [r for r, count in rank_counts.items() if count == 3][0]
        kickers = sorted([r for r in ranks if r != trips], reverse=True)
        return 4, f"Three {_rank_name(trips)}s"
    
    # Two Pair
    pairs = [r for r, count in rank_counts.items() if count == 2]
    if len(pairs) == 2:
        pairs.sort(reverse=True)
        kicker = [r for r in ranks if r not in pairs][0]
        return 3, f"Two Pair ({_rank_name(pairs[0])}s and {_rank_name(pairs[1])}s)"
    
    # One Pair
    if len(pairs) == 1:
        kickers = sorted([r for r in ranks if r != pairs[0]], reverse=True)
        return 2, f"Pair of {_rank_name(pairs[0])}s"
    
    # High Card
    return 1, f"High Card ({_rank_name(sorted_ranks[0])})"


def _is_straight(ranks: List[int]) -> bool:
    """Check if ranks form a straight (A-2-3-4-5 or 2-3-4-5-6, etc.)."""
    sorted_ranks = sorted(set(ranks))
    if len(sorted_ranks) != 5:
        return False
    
    # Check for regular straight
    if sorted_ranks == list(range(sorted_ranks[0], sorted_ranks[0] + 5)):
        return True
    
    # Check for A-2-3-4-5 (wheel)
    if sorted_ranks == [2, 3, 4, 5, 14]:
        return True
    
    return False


def _rank_name(value: int) -> str:
    """Convert rank value to name."""
    value_to_rank = {v: k for k, v in RANK_TO_VALUE.items()}
    rank = value_to_rank.get(value, str(value))
    if rank == "T":
        return "Ten"
    if rank == "J":
        return "Jack"
    if rank == "Q":
        return "Queen"
    if rank == "K":
        return "King"
    if rank == "A":
        return "Ace"
    return rank


__all__ = [
    "display_cards_horizontal",
    "display_cards_simple",
    "evaluate_best_hand",
]

