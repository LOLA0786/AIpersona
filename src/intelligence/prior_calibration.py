"""
Prior Calibration
Adjust Bayesian priors based on real market data
"""

import json
from typing import Dict, List, Any, Optional
from pathlib import Path
import numpy as np

from src.core.logger import get_logger
from src.core.exceptions import MarketIntelligenceError

logger = get_logger(__name__)


class PriorCalibrator:
    """
    Calibrate Bayesian priors using real market data

    Features:
    - Adjust base adoption rates
    - Calibrate segment-specific priors
    - Update confidence intervals
    - Improve prediction accuracy

    Usage:
        calibrator = PriorCalibrator()
        calibrator.load_market_priors(priors_from_analyzer)
        adjusted = calibrator.calibrate_simulation_config(config)
    """

    def __init__(self):
        """Initialize Prior Calibrator"""
        self.market_priors = None
        self.calibration_history = []
        logger.info("PriorCalibrator initialized")

    def load_market_priors(self, market_priors: Dict[str, Any]) -> None:
        """
        Load market priors from MarketAnalyzer

        Args:
            market_priors: Output from MarketAnalyzer.extract_market_priors()
        """
        self.market_priors = market_priors
        logger.info(
            f"Loaded market priors: "
            f"base_adoption={market_priors['base_adoption_rate']*100:.1f}% "
            f"from {market_priors['products_analyzed']} products"
        )

    def calibrate_simulation_config(
        self,
        current_config: Dict[str, Any],
        calibration_strength: float = 0.7
    ) -> Dict[str, Any]:
        """
        Calibrate simulation config with market priors

        Args:
            current_config: Current simulation configuration
            calibration_strength: How much to weight market priors (0-1)
                                 0 = ignore market data
                                 1 = fully adopt market data

        Returns:
            Calibrated configuration
        """
        if not self.market_priors:
            raise MarketIntelligenceError(
                "No market priors loaded. Call load_market_priors() first.",
                error_code="NO_PRIORS"
            )

        logger.info(f"Calibrating simulation config (strength={calibration_strength})")

        calibrated = current_config.copy()

        # Adjust base adoption rate
        if 'base_adoption_rate' in self.market_priors:
            market_rate = self.market_priors['base_adoption_rate']
            current_rate = current_config.get('base_adoption_rate', 0.5)

            calibrated['base_adoption_rate'] = (
                current_rate * (1 - calibration_strength) +
                market_rate * calibration_strength
            )

            logger.info(
                f"Base adoption: {current_rate*100:.1f}% → {calibrated['base_adoption_rate']*100:.1f}%"
            )

        # Adjust variance
        if 'adoption_variance' in self.market_priors:
            calibrated['adoption_variance'] = self.market_priors['adoption_variance']

        # Adjust segment priors
        if 'segment_priors' in self.market_priors:
            calibrated['segment_priors'] = self._calibrate_segment_priors(
                current_config.get('segment_priors', {}),
                self.market_priors['segment_priors'],
                calibration_strength
            )

        # Adjust confidence
        if 'confidence_adjustment' in self.market_priors:
            calibrated['confidence_multiplier'] = self.market_priors['confidence_adjustment']

        # Record calibration
        self.calibration_history.append({
            'timestamp': np.datetime64('now').astype(str),
            'base_adoption_before': current_config.get('base_adoption_rate', 0.5),
            'base_adoption_after': calibrated['base_adoption_rate'],
            'calibration_strength': calibration_strength,
            'products_used': self.market_priors['products_analyzed']
        })

        logger.info("Calibration complete")

        return calibrated

    def suggest_adjustments(
        self,
        simulation_result: Dict[str, Any],
        target_product: str
    ) -> List[str]:
        """
        Suggest adjustments based on simulation results

        Args:
            simulation_result: Output from market simulation
            target_product: Real product we're comparing against

        Returns:
            List of adjustment recommendations
        """
        if not self.market_priors:
            return ["Load market priors first with load_market_priors()"]

        suggestions = []

        # Compare predicted vs typical market adoption
        predicted = simulation_result.get('bayesian_prediction', {}).get('adoption_probability', 0.5)
        market_typical = self.market_priors['base_adoption_rate']

        diff = predicted - market_typical

        if abs(diff) > 0.10:  # >10% difference
            if diff > 0:
                suggestions.append(
                    f"⚠️ Prediction {diff*100:.1f}% higher than market average. "
                    f"Consider: Are success factors realistic? Reduce base prior by {diff*100/2:.1f}%"
                )
            else:
                suggestions.append(
                    f"⚠️ Prediction {abs(diff)*100:.1f}% lower than market average. "
                    f"Consider: Are barriers overestimated? Increase base prior by {abs(diff)*100/2:.1f}%"
                )

        # Check confidence calibration
        pred_confidence = simulation_result.get('bayesian_prediction', {}).get('confidence', 0.5)
        market_confidence = self.market_priors.get('confidence_adjustment', 0.7)

        if abs(pred_confidence - market_confidence) > 0.15:
            suggestions.append(
                f"📊 Confidence level differs from market. "
                f"Market typical: {market_confidence:.0%}, Yours: {pred_confidence:.0%}. "
                f"Review uncertainty assumptions."
            )

        # Check segment alignment
        if 'segment_priors' in self.market_priors:
            suggestions.append(
                f"✅ {len(self.market_priors['segment_priors'])} segment priors available. "
                f"Use calibrate_simulation_config() to apply."
            )

        # Timeline suggestions
        if 'timeline_priors' in self.market_priors:
            timeline = self.market_priors['timeline_priors']
            suggestions.append(
                f"⏱️ Market data shows {timeline['avg_months_to_10_percent']:.0f} months to 10% adoption. "
                f"Adjust simulation rounds accordingly."
            )

        if not suggestions:
            suggestions.append("✅ Predictions align well with market data. No major adjustments needed.")

        return suggestions

    def compare_scenarios(
        self,
        uncalibrated_result: Dict[str, Any],
        calibrated_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Compare uncalibrated vs calibrated predictions

        Args:
            uncalibrated_result: Simulation result before calibration
            calibrated_result: Simulation result after calibration

        Returns:
            Comparison report
        """
        uncal_pred = uncalibrated_result.get('bayesian_prediction', {}).get('adoption_probability', 0)
        cal_pred = calibrated_result.get('bayesian_prediction', {}).get('adoption_probability', 0)

        change = cal_pred - uncal_pred
        change_pct = (change / uncal_pred * 100) if uncal_pred > 0 else 0

        comparison = {
            'uncalibrated_adoption': uncal_pred * 100,
            'calibrated_adoption': cal_pred * 100,
            'absolute_change': change * 100,
            'percent_change': change_pct,
            'direction': 'INCREASED' if change > 0 else 'DECREASED' if change < 0 else 'UNCHANGED',
            'calibration_impact': self._assess_impact(abs(change_pct)),
            'recommendation': self._get_scenario_recommendation(change, change_pct)
        }

        logger.info(
            f"Scenario comparison: {uncal_pred*100:.1f}% → {cal_pred*100:.1f}% "
            f"({comparison['direction']} by {abs(change)*100:.1f}%)"
        )

        return comparison

    def export_calibrated_priors(self, output_path: str) -> Path:
        """
        Export calibrated priors for reuse

        Args:
            output_path: Where to save calibrated priors

        Returns:
            Path to saved file
        """
        if not self.market_priors:
            raise MarketIntelligenceError(
                "No market priors to export",
                error_code="NO_PRIORS"
            )

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        export_data = {
            'market_priors': self.market_priors,
            'calibration_history': self.calibration_history,
            'exported_at': np.datetime64('now').astype(str)
        }

        with open(output_file, 'w') as f:
            json.dump(export_data, f, indent=2)

        logger.info(f"Calibrated priors exported to {output_file}")

        return output_file

    def import_calibrated_priors(self, input_path: str) -> None:
        """
        Import previously calibrated priors

        Args:
            input_path: Path to calibrated priors file
        """
        input_file = Path(input_path)

        if not input_file.exists():
            raise MarketIntelligenceError(
                f"Priors file not found: {input_file}",
                error_code="FILE_NOT_FOUND"
            )

        with open(input_file, 'r') as f:
            data = json.load(f)

        self.market_priors = data['market_priors']
        self.calibration_history = data.get('calibration_history', [])

        logger.info(f"Imported calibrated priors from {input_file}")

    def _calibrate_segment_priors(
        self,
        current_priors: Dict[str, float],
        market_priors: Dict[str, float],
        strength: float
    ) -> Dict[str, float]:
        """Calibrate segment-specific priors"""

        calibrated = {}

        # For segments in both current and market data
        for segment in set(current_priors.keys()) | set(market_priors.keys()):
            current = current_priors.get(segment, 0.5)
            market = market_priors.get(segment, current)

            calibrated[segment] = (
                current * (1 - strength) +
                market * strength
            )

        return calibrated

    def _assess_impact(self, change_pct: float) -> str:
        """Assess impact of calibration"""
        if change_pct < 5:
            return "MINIMAL"
        elif change_pct < 15:
            return "MODERATE"
        elif change_pct < 30:
            return "SIGNIFICANT"
        else:
            return "MAJOR"

    def _get_scenario_recommendation(self, change: float, change_pct: float) -> str:
        """Get recommendation based on scenario comparison"""

        if abs(change_pct) < 5:
            return "Original simulation was well-calibrated. Minor adjustment applied."
        elif change > 0:
            return (
                f"Market data suggests {change*100:.1f}% higher adoption than original prediction. "
                f"Use calibrated version for more realistic projections."
            )
        else:
            return (
                f"Market data suggests {abs(change)*100:.1f}% lower adoption than original prediction. "
                f"Original may have been optimistic. Use calibrated version for conservative estimates."
            )
