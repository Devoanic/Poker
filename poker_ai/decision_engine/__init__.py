"""
Decision engine package exports.
"""

from .hand_evaluator import HandEvaluation, HandEvaluator
from .opponent_model import OpponentModel, OpponentStats
from .risk_manager import RiskAssessment, RiskManager
from .rl_agent import BaseRLAgent, RandomPolicyAgent, RLConfig

# ML agent is optional (requires PyTorch)
try:
    from .ml_agent import MLAgent, StateEncoder
    from .ml_strategy import MLStrategyModule
    ML_AVAILABLE = True
except ImportError:
    MLAgent = None
    StateEncoder = None
    MLStrategyModule = None
    ML_AVAILABLE = False

from .strategy import StrategyConfig, StrategyModule

__all__ = [
    "BaseRLAgent",
    "HandEvaluation",
    "HandEvaluator",
    "MLAgent" if ML_AVAILABLE else None,
    "MLStrategyModule" if ML_AVAILABLE else None,
    "OpponentModel",
    "OpponentStats",
    "RandomPolicyAgent",
    "RiskAssessment",
    "RiskManager",
    "RLConfig",
    "StateEncoder" if ML_AVAILABLE else None,
    "StrategyConfig",
    "StrategyModule",
]

# Filter out None values
__all__ = [x for x in __all__ if x is not None]
