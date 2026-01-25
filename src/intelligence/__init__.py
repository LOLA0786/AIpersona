"""
Market Intelligence Module
Uses Claude API to analyze real products and calibrate simulations with market data
"""

from .market_analyzer import MarketAnalyzer
from .competitive_intel import CompetitiveIntel
from .prior_calibration import PriorCalibrator

__all__ = [
    "MarketAnalyzer",
    "CompetitiveIntel",
    "PriorCalibrator",
]

__version__ = "1.0.0"
