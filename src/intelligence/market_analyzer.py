"""
Market Analyzer
Uses Claude API to analyze real product launches and extract market patterns
"""

import json
import os
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime
import anthropic

from src.core.logger import get_logger
from src.core.exceptions import MarketIntelligenceError

logger = get_logger(__name__)


class MarketAnalyzer:
    """
    Analyze real products using Claude API to extract market insights

    Features:
    - Analyze product launch success rates
    - Extract adoption patterns
    - Identify market segments
    - Calibrate Bayesian priors

    Usage:
        analyzer = MarketAnalyzer(api_key="your-api-key")
        result = analyzer.analyze_product("ChatGPT", "India")
        print(result['adoption_estimate'])
    """

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-sonnet-4-5-20250929"):
        """
        Initialize Market Analyzer

        Args:
            api_key: Anthropic API key (or set ANTHROPIC_API_KEY env var)
            model: Claude model to use
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise MarketIntelligenceError(
                "No API key provided. Set ANTHROPIC_API_KEY env var or pass api_key parameter",
                error_code="MISSING_API_KEY"
            )

        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model
        logger.info(f"MarketAnalyzer initialized with model: {model}")

    def analyze_product(
        self,
        product_name: str,
        market: str = "India",
        category: str = "Technology",
        include_competitors: bool = True
    ) -> Dict[str, Any]:
        """
        Analyze a real product's market performance

        Args:
            product_name: Product to analyze (e.g., "ChatGPT", "Swiggy", "Paytm")
            market: Geographic market (default: "India")
            category: Product category
            include_competitors: Whether to include competitor analysis

        Returns:
            Dictionary with:
                - adoption_estimate: Estimated adoption rate
                - market_size: Addressable market size
                - timeline: Adoption timeline
                - segments: Top performing segments
                - competitors: Competitive landscape
                - success_factors: Key success drivers
                - barriers: Adoption barriers
                - recommendations: Calibration recommendations
        """
        logger.info(f"Analyzing product: {product_name} in {market}")

        prompt = self._build_analysis_prompt(
            product_name, market, category, include_competitors
        )

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                temperature=0.3,  # Lower temperature for factual analysis
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # Parse response
            content = response.content[0].text
            result = self._parse_analysis_response(content)

            # Add metadata
            result['analyzed_at'] = datetime.now().isoformat()
            result['product_name'] = product_name
            result['market'] = market
            result['category'] = category

            logger.info(f"Analysis complete: {product_name} adoption ~{result.get('adoption_estimate', {}).get('base', 0)*100:.1f}%")

            return result

        except Exception as e:
            logger.error(f"Error analyzing product {product_name}: {e}", exc_info=True)
            raise MarketIntelligenceError(
                f"Failed to analyze product: {product_name}",
                error_code="ANALYSIS_FAILED",
                product=product_name,
                error=str(e)
            )

    def compare_with_simulation(
        self,
        simulation_result: Dict[str, Any],
        real_product: str,
        market: str = "India"
    ) -> Dict[str, Any]:
        """
        Compare simulation results with real product performance

        Args:
            simulation_result: Our market simulation result
            real_product: Real product to compare against
            market: Geographic market

        Returns:
            Comparison report with accuracy metrics
        """
        logger.info(f"Comparing simulation with {real_product}")

        # Analyze real product
        real_data = self.analyze_product(real_product, market)

        # Extract our prediction
        our_prediction = simulation_result.get('bayesian_prediction', {}).get('adoption_probability', 0)

        # Extract real adoption
        real_adoption = real_data.get('adoption_estimate', {}).get('base', 0)

        # Calculate accuracy
        error = abs(our_prediction - real_adoption)
        accuracy = (1 - error) * 100

        comparison = {
            'our_prediction': our_prediction * 100,
            'real_adoption': real_adoption * 100,
            'error_percentage': error * 100,
            'accuracy': accuracy,
            'comparison_grade': self._grade_accuracy(accuracy),
            'real_product': real_product,
            'our_product': simulation_result.get('product', 'Unknown'),
            'segments_match': self._compare_segments(simulation_result, real_data),
            'timing_match': self._compare_timeline(simulation_result, real_data),
            'calibration_recommendations': self._get_calibration_recommendations(
                our_prediction, real_adoption, real_data
            )
        }

        logger.info(f"Comparison complete: {accuracy:.1f}% accuracy ({comparison['comparison_grade']})")

        return comparison

    def extract_market_priors(
        self,
        products: List[str],
        market: str = "India",
        category: str = "Technology"
    ) -> Dict[str, Any]:
        """
        Extract Bayesian priors from multiple real products

        Args:
            products: List of products to analyze
            market: Geographic market
            category: Product category

        Returns:
            Calibrated priors for Bayesian simulation
        """
        logger.info(f"Extracting market priors from {len(products)} products")

        analyses = []
        for product in products:
            try:
                result = self.analyze_product(product, market, category, include_competitors=False)
                analyses.append(result)
            except Exception as e:
                logger.warning(f"Failed to analyze {product}: {e}")
                continue

        if not analyses:
            raise MarketIntelligenceError(
                "No products successfully analyzed",
                error_code="NO_DATA",
                products=products
            )

        # Aggregate insights
        priors = {
            'base_adoption_rate': self._calculate_mean_adoption(analyses),
            'adoption_variance': self._calculate_adoption_variance(analyses),
            'segment_priors': self._extract_segment_priors(analyses),
            'timeline_priors': self._extract_timeline_priors(analyses),
            'success_factor_priors': self._extract_success_factors(analyses),
            'barrier_priors': self._extract_barriers(analyses),
            'confidence_adjustment': self._calculate_confidence_adjustment(analyses),
            'products_analyzed': len(analyses),
            'market': market,
            'category': category,
            'extracted_at': datetime.now().isoformat()
        }

        logger.info(f"Priors extracted: base adoption {priors['base_adoption_rate']*100:.1f}%")

        return priors

    def _build_analysis_prompt(
        self,
        product_name: str,
        market: str,
        category: str,
        include_competitors: bool
    ) -> str:
        """Build analysis prompt for Claude"""

        prompt = f"""Analyze the market performance of {product_name} in {market} ({category} category).

Provide a detailed analysis in JSON format with the following structure:

{{
    "adoption_estimate": {{
        "base": <float 0-1>,
        "optimistic": <float 0-1>,
        "pessimistic": <float 0-1>,
        "confidence": "HIGH|MEDIUM|LOW"
    }},
    "market_size": {{
        "total_addressable_market": <number>,
        "serviceable_market": <number>,
        "active_users": <number>,
        "units": "users|households|businesses"
    }},
    "timeline": {{
        "launch_year": <year>,
        "months_to_10_percent": <months>,
        "months_to_25_percent": <months>,
        "months_to_50_percent": <months>,
        "current_maturity": "EARLY|GROWTH|MATURE|DECLINE"
    }},
    "segments": [
        {{
            "name": "<segment name>",
            "adoption_rate": <float 0-1>,
            "characteristics": ["<trait1>", "<trait2>"],
            "market_size": <number>
        }}
    ],
    "success_factors": [
        {{
            "factor": "<factor name>",
            "impact": "HIGH|MEDIUM|LOW",
            "description": "<explanation>"
        }}
    ],
    "barriers": [
        {{
            "barrier": "<barrier name>",
            "severity": "HIGH|MEDIUM|LOW",
            "affected_segments": ["<segment1>", "<segment2>"]
        }}
    ]"""

        if include_competitors:
            prompt += """,
    "competitors": [
        {
            "name": "<competitor name>",
            "market_share": <float 0-1>,
            "positioning": "<differentiation>"
        }
    ]"""

        prompt += """
}

Base your analysis on:
1. Public data (news articles, company reports, market research)
2. Known adoption patterns in similar products
3. Market-specific factors (regulatory, cultural, economic)
4. Segment-level insights (urban vs rural, age groups, income levels)

Be specific with numbers where possible, but use reasonable estimates based on available data.
If exact data is unavailable, provide educated estimates with appropriate confidence levels.

Return ONLY the JSON response, no additional text."""

        return prompt

    def _parse_analysis_response(self, content: str) -> Dict[str, Any]:
        """Parse Claude's JSON response"""

        try:
            # Extract JSON from response (may have markdown code blocks)
            if "```json" in content:
                start = content.find("```json") + 7
                end = content.find("```", start)
                content = content[start:end].strip()
            elif "```" in content:
                start = content.find("```") + 3
                end = content.find("```", start)
                content = content[start:end].strip()

            result = json.loads(content)
            return result

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.debug(f"Raw content: {content[:500]}")
            raise MarketIntelligenceError(
                "Failed to parse Claude response",
                error_code="PARSE_ERROR",
                error=str(e)
            )

    def _grade_accuracy(self, accuracy: float) -> str:
        """Grade accuracy percentage"""
        if accuracy >= 95:
            return "A+ (Excellent)"
        elif accuracy >= 90:
            return "A (Very Good)"
        elif accuracy >= 85:
            return "B+ (Good)"
        elif accuracy >= 80:
            return "B (Acceptable)"
        elif accuracy >= 75:
            return "C (Fair)"
        else:
            return "D (Needs Improvement)"

    def _compare_segments(
        self,
        simulation: Dict[str, Any],
        real_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compare segment predictions"""

        # This is simplified - in production, match segments by characteristics
        return {
            'status': 'MATCH' if len(real_data.get('segments', [])) > 0 else 'NO_DATA',
            'segments_identified': len(real_data.get('segments', [])),
            'note': 'Detailed segment matching requires persona-level comparison'
        }

    def _compare_timeline(
        self,
        simulation: Dict[str, Any],
        real_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compare adoption timeline"""

        timeline = real_data.get('timeline', {})
        return {
            'maturity_stage': timeline.get('current_maturity', 'UNKNOWN'),
            'adoption_speed': 'FAST' if timeline.get('months_to_10_percent', 24) < 12 else 'MODERATE',
            'note': 'Timeline comparison shows market velocity'
        }

    def _get_calibration_recommendations(
        self,
        our_pred: float,
        real_adoption: float,
        real_data: Dict[str, Any]
    ) -> List[str]:
        """Get recommendations for calibrating our model"""

        recommendations = []

        error = abs(our_pred - real_adoption)

        if error > 0.15:  # >15% error
            if our_pred < real_adoption:
                recommendations.append(
                    f"Our model is conservative. Consider increasing base adoption prior by {(real_adoption - our_pred)*100:.1f}%"
                )
            else:
                recommendations.append(
                    f"Our model is optimistic. Consider decreasing base adoption prior by {(our_pred - real_adoption)*100:.1f}%"
                )

        # Check success factors
        success_factors = real_data.get('success_factors', [])
        high_impact = [f for f in success_factors if f.get('impact') == 'HIGH']
        if len(high_impact) > 2:
            recommendations.append(
                f"Real product has {len(high_impact)} high-impact success factors. Consider adding feature-based priors."
            )

        # Check barriers
        barriers = real_data.get('barriers', [])
        high_severity = [b for b in barriers if b.get('severity') == 'HIGH']
        if len(high_severity) > 0:
            recommendations.append(
                f"Real product faces {len(high_severity)} high-severity barriers. Adjust confidence intervals wider."
            )

        if not recommendations:
            recommendations.append("Model predictions are well-calibrated. No major adjustments needed.")

        return recommendations

    def _calculate_mean_adoption(self, analyses: List[Dict]) -> float:
        """Calculate mean adoption rate across products"""
        adoptions = [a['adoption_estimate']['base'] for a in analyses if 'adoption_estimate' in a]
        return sum(adoptions) / len(adoptions) if adoptions else 0.5

    def _calculate_adoption_variance(self, analyses: List[Dict]) -> float:
        """Calculate variance in adoption rates"""
        adoptions = [a['adoption_estimate']['base'] for a in analyses if 'adoption_estimate' in a]
        if len(adoptions) < 2:
            return 0.1
        mean = sum(adoptions) / len(adoptions)
        variance = sum((x - mean) ** 2 for x in adoptions) / len(adoptions)
        return variance ** 0.5  # Standard deviation

    def _extract_segment_priors(self, analyses: List[Dict]) -> Dict[str, float]:
        """Extract segment-level priors"""

        segment_adoptions = {}
        for analysis in analyses:
            for segment in analysis.get('segments', []):
                name = segment.get('name', 'Unknown')
                rate = segment.get('adoption_rate', 0.5)

                if name not in segment_adoptions:
                    segment_adoptions[name] = []
                segment_adoptions[name].append(rate)

        # Average adoption per segment
        return {
            seg: sum(rates) / len(rates)
            for seg, rates in segment_adoptions.items()
        }

    def _extract_timeline_priors(self, analyses: List[Dict]) -> Dict[str, float]:
        """Extract timeline priors"""

        timelines = []
        for analysis in analyses:
            timeline = analysis.get('timeline', {})
            if 'months_to_10_percent' in timeline:
                timelines.append(timeline['months_to_10_percent'])

        if not timelines:
            return {'avg_months_to_10_percent': 12.0}

        return {
            'avg_months_to_10_percent': sum(timelines) / len(timelines),
            'min_months': min(timelines),
            'max_months': max(timelines)
        }

    def _extract_success_factors(self, analyses: List[Dict]) -> List[Dict]:
        """Extract common success factors"""

        factor_counts = {}
        for analysis in analyses:
            for factor in analysis.get('success_factors', []):
                name = factor.get('factor', 'Unknown')
                impact = factor.get('impact', 'MEDIUM')

                if name not in factor_counts:
                    factor_counts[name] = {'count': 0, 'impacts': []}

                factor_counts[name]['count'] += 1
                factor_counts[name]['impacts'].append(impact)

        # Return top factors
        sorted_factors = sorted(
            factor_counts.items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )

        return [
            {
                'factor': name,
                'frequency': data['count'] / len(analyses),
                'typical_impact': max(set(data['impacts']), key=data['impacts'].count)
            }
            for name, data in sorted_factors[:10]
        ]

    def _extract_barriers(self, analyses: List[Dict]) -> List[Dict]:
        """Extract common barriers"""

        barrier_counts = {}
        for analysis in analyses:
            for barrier in analysis.get('barriers', []):
                name = barrier.get('barrier', 'Unknown')
                severity = barrier.get('severity', 'MEDIUM')

                if name not in barrier_counts:
                    barrier_counts[name] = {'count': 0, 'severities': []}

                barrier_counts[name]['count'] += 1
                barrier_counts[name]['severities'].append(severity)

        # Return top barriers
        sorted_barriers = sorted(
            barrier_counts.items(),
            key=lambda x: x[1]['count'],
            reverse=True
        )

        return [
            {
                'barrier': name,
                'frequency': data['count'] / len(analyses),
                'typical_severity': max(set(data['severities']), key=data['severities'].count)
            }
            for name, data in sorted_barriers[:10]
        ]

    def _calculate_confidence_adjustment(self, analyses: List[Dict]) -> float:
        """Calculate confidence adjustment factor"""

        confidences = []
        for analysis in analyses:
            conf = analysis.get('adoption_estimate', {}).get('confidence', 'MEDIUM')
            if conf == 'HIGH':
                confidences.append(0.9)
            elif conf == 'LOW':
                confidences.append(0.5)
            else:
                confidences.append(0.7)

        return sum(confidences) / len(confidences) if confidences else 0.7
