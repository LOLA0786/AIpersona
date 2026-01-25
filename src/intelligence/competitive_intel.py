"""
Competitive Intelligence
Analyze competitive landscape and positioning
"""

import json
from typing import Dict, List, Any, Optional
from datetime import datetime
import anthropic
import os

from src.core.logger import get_logger
from src.core.exceptions import MarketIntelligenceError

logger = get_logger(__name__)


class CompetitiveIntel:
    """
    Analyze competitive landscape using Claude API

    Features:
    - Identify competitors in market
    - Analyze market positioning
    - Extract competitive advantages
    - Identify market gaps and opportunities

    Usage:
        intel = CompetitiveIntel(api_key="your-api-key")
        landscape = intel.analyze_landscape("AI Chatbot", "India")
        print(landscape['market_leaders'])
    """

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-sonnet-4-5-20250929"):
        """
        Initialize Competitive Intelligence

        Args:
            api_key: Anthropic API key
            model: Claude model to use
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise MarketIntelligenceError(
                "No API key provided",
                error_code="MISSING_API_KEY"
            )

        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.model = model
        logger.info(f"CompetitiveIntel initialized with model: {model}")

    def analyze_landscape(
        self,
        product_category: str,
        market: str = "India",
        include_pricing: bool = True,
        include_features: bool = True
    ) -> Dict[str, Any]:
        """
        Analyze competitive landscape

        Args:
            product_category: Category to analyze (e.g., "AI Chatbot", "Food Delivery")
            market: Geographic market
            include_pricing: Include pricing analysis
            include_features: Include feature comparison

        Returns:
            Competitive landscape analysis
        """
        logger.info(f"Analyzing competitive landscape: {product_category} in {market}")

        prompt = self._build_landscape_prompt(
            product_category, market, include_pricing, include_features
        )

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                temperature=0.3,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            content = response.content[0].text
            result = self._parse_response(content)

            result['analyzed_at'] = datetime.now().isoformat()
            result['product_category'] = product_category
            result['market'] = market

            logger.info(f"Landscape analysis complete: {len(result.get('competitors', []))} competitors identified")

            return result

        except Exception as e:
            logger.error(f"Error analyzing landscape: {e}", exc_info=True)
            raise MarketIntelligenceError(
                f"Failed to analyze competitive landscape",
                error_code="LANDSCAPE_ANALYSIS_FAILED",
                error=str(e)
            )

    def find_market_gaps(
        self,
        product_category: str,
        market: str = "India",
        our_features: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Identify market gaps and opportunities

        Args:
            product_category: Category to analyze
            market: Geographic market
            our_features: Our product features (to find differentiation)

        Returns:
            Market gaps and opportunities
        """
        logger.info(f"Finding market gaps in {product_category}")

        prompt = f"""Analyze the {product_category} market in {market} and identify:

1. **Unmet Needs**: Customer needs not well-served by current offerings
2. **Underserved Segments**: Market segments neglected by major players
3. **Feature Gaps**: Important features missing from most products
4. **Price Gaps**: Pricing tiers with limited competition
5. **Distribution Gaps**: Channels or regions with weak coverage

"""

        if our_features:
            prompt += f"""
Our product has these features:
{json.dumps(our_features, indent=2)}

Also analyze:
6. **Differentiation Opportunities**: How our features create competitive advantage
7. **Blue Ocean Potential**: Untapped market spaces we could dominate
"""

        prompt += """
Return analysis in JSON format:
{
    "unmet_needs": [
        {"need": "<description>", "severity": "HIGH|MEDIUM|LOW", "market_size": "<estimate>"}
    ],
    "underserved_segments": [
        {"segment": "<name>", "size": <number>, "why_underserved": "<reason>"}
    ],
    "feature_gaps": [
        {"feature": "<name>", "importance": "HIGH|MEDIUM|LOW", "competitive_advantage": "<description>"}
    ],
    "price_gaps": [
        {"price_point": "<range>", "opportunity": "<description>"}
    ],
    "distribution_gaps": [
        {"channel": "<name>", "coverage": "<percentage>", "opportunity": "<description>"}
    ]"""

        if our_features:
            prompt += """,
    "differentiation_opportunities": [
        {"our_feature": "<name>", "competitive_edge": "<description>", "impact": "HIGH|MEDIUM|LOW"}
    ],
    "blue_ocean_potential": {
        "untapped_space": "<description>",
        "estimated_market_size": <number>,
        "barriers_to_entry": ["<barrier1>", "<barrier2>"],
        "time_to_market_dominance": "<estimate>"
    }"""

        prompt += """
}

Be specific and data-driven where possible."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                temperature=0.4,  # Slightly higher for creative gap identification
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            content = response.content[0].text
            result = self._parse_response(content)

            logger.info(f"Market gaps identified: {len(result.get('unmet_needs', []))} unmet needs")

            return result

        except Exception as e:
            logger.error(f"Error finding market gaps: {e}", exc_info=True)
            raise MarketIntelligenceError(
                "Failed to identify market gaps",
                error_code="GAP_ANALYSIS_FAILED",
                error=str(e)
            )

    def positioning_strategy(
        self,
        our_product: str,
        our_features: List[str],
        target_segments: List[str],
        market: str = "India"
    ) -> Dict[str, Any]:
        """
        Generate positioning strategy vs competitors

        Args:
            our_product: Our product name/description
            our_features: Our key features
            target_segments: Target customer segments
            market: Geographic market

        Returns:
            Positioning strategy and recommendations
        """
        logger.info(f"Generating positioning strategy for {our_product}")

        prompt = f"""Create a competitive positioning strategy for our product in {market}:

**Our Product**: {our_product}

**Our Features**:
{json.dumps(our_features, indent=2)}

**Target Segments**:
{json.dumps(target_segments, indent=2)}

Provide positioning strategy in JSON format:
{{
    "positioning_statement": "<concise statement>",
    "unique_value_proposition": "<what makes us different>",
    "competitive_advantages": [
        {{"advantage": "<name>", "strength": "HIGH|MEDIUM|LOW", "defensibility": "<how sustainable>"}}
    ],
    "target_positioning": [
        {{"segment": "<name>", "message": "<positioning message>", "differentiation": "<vs competitors>"}}
    ],
    "pricing_strategy": {{
        "recommended_tier": "PREMIUM|MID|VALUE",
        "rationale": "<reasoning>",
        "competitive_comparison": "<vs competitors>"
    }},
    "go_to_market": {{
        "primary_channels": ["<channel1>", "<channel2>"],
        "messaging": "<core message>",
        "early_adopter_focus": ["<segment1>", "<segment2>"]
    }},
    "risks": [
        {{"risk": "<description>", "mitigation": "<strategy>"}}
    ],
    "success_metrics": [
        {{"metric": "<name>", "target": "<value>", "timeline": "<timeframe>"}}
    ]
}}"""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                temperature=0.5,  # Balanced for strategy
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            content = response.content[0].text
            result = self._parse_response(content)

            logger.info(f"Positioning strategy generated: {result.get('positioning_statement', 'N/A')[:50]}...")

            return result

        except Exception as e:
            logger.error(f"Error generating positioning strategy: {e}", exc_info=True)
            raise MarketIntelligenceError(
                "Failed to generate positioning strategy",
                error_code="POSITIONING_FAILED",
                error=str(e)
            )

    def _build_landscape_prompt(
        self,
        product_category: str,
        market: str,
        include_pricing: bool,
        include_features: bool
    ) -> str:
        """Build competitive landscape prompt"""

        prompt = f"""Analyze the competitive landscape for {product_category} in {market}.

Provide analysis in JSON format:
{{
    "market_overview": {{
        "market_size": <number>,
        "growth_rate": <percentage>,
        "maturity": "EMERGING|GROWTH|MATURE|DECLINING",
        "concentration": "FRAGMENTED|CONSOLIDATED|MONOPOLISTIC"
    }},
    "market_leaders": [
        {{
            "name": "<company name>",
            "market_share": <float 0-1>,
            "positioning": "<value proposition>",
            "strengths": ["<strength1>", "<strength2>"],
            "weaknesses": ["<weakness1>", "<weakness2>"]
        }}
    ],
    "competitors": [
        {{
            "name": "<company name>",
            "market_share": <float 0-1>,
            "target_segment": "<segment>",
            "differentiation": "<key differentiator>"
        }}
    ]"""

        if include_pricing:
            prompt += """,
    "pricing_landscape": {
        "premium_tier": {"range": "<price range>", "players": ["<company1>"]},
        "mid_tier": {"range": "<price range>", "players": ["<company1>"]},
        "value_tier": {"range": "<price range>", "players": ["<company1>"]}
    }"""

        if include_features:
            prompt += """,
    "feature_comparison": [
        {
            "feature": "<feature name>",
            "availability": "STANDARD|COMMON|RARE|UNIQUE",
            "leaders": ["<company1>", "<company2>"]
        }
    ]"""

        prompt += """,
    "market_trends": [
        {"trend": "<description>", "impact": "HIGH|MEDIUM|LOW", "timeline": "<timeframe>"}
    ],
    "barriers_to_entry": [
        {"barrier": "<description>", "severity": "HIGH|MEDIUM|LOW"}
    ]
}

Base analysis on real market data for {market}."""

        return prompt

    def _parse_response(self, content: str) -> Dict[str, Any]:
        """Parse JSON response from Claude"""

        try:
            # Extract JSON
            if "```json" in content:
                start = content.find("```json") + 7
                end = content.find("```", start)
                content = content[start:end].strip()
            elif "```" in content:
                start = content.find("```") + 3
                end = content.find("```", start)
                content = content[start:end].strip()

            return json.loads(content)

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
            raise MarketIntelligenceError(
                "Failed to parse response",
                error_code="PARSE_ERROR",
                error=str(e)
            )
