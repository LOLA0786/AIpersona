"""
Chart Generator
Create charts and visualizations for PDF reports
"""

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for server use

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Optional
import json

from src.core.logger import get_logger

logger = get_logger(__name__)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)
plt.rcParams['font.size'] = 10


class ChartGenerator:
    """
    Generate charts for PDF reports

    Usage:
        generator = ChartGenerator(output_dir="reports/charts")
        generator.adoption_curve(market_data, "adoption_curve.png")
        generator.segment_breakdown(personas, "segments.png")
    """

    def __init__(self, output_dir: str = "reports/charts"):
        """
        Initialize chart generator

        Args:
            output_dir: Directory to save chart images
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"ChartGenerator initialized: output_dir={output_dir}")

    def adoption_curve(
        self,
        market_data: Dict[str, Any],
        filename: str,
        bayesian: bool = False
    ) -> Path:
        """
        Generate adoption curve chart

        Args:
            market_data: Market simulation result
            filename: Output filename
            bayesian: Whether data includes Bayesian predictions

        Returns:
            Path to saved chart
        """
        fig, ax = plt.subplots(figsize=(10, 6))

        rounds = []
        adoption = []
        confidence_lower = []
        confidence_upper = []

        # Extract data from market simulation
        for summary in market_data.get("round_summaries", []):
            rounds.append(summary["round"])
            adoption.append(summary["avg_adoption_prob"] * 100)

            if bayesian and "avg_uncertainty" in summary:
                # Bayesian data includes uncertainty
                uncertainty = summary.get("avg_uncertainty", 0) * 1.96 * 100  # 95% CI
                confidence_lower.append(max(0, adoption[-1] - uncertainty))
                confidence_upper.append(min(100, adoption[-1] + uncertainty))

        # Plot main line
        ax.plot(rounds, adoption, 'o-', linewidth=2, markersize=8,
                label='Adoption Probability', color='#2E86DE')

        # Plot confidence band if available
        if bayesian and confidence_lower:
            ax.fill_between(rounds, confidence_lower, confidence_upper,
                           alpha=0.2, color='#2E86DE', label='95% Confidence Interval')

        # Styling
        ax.set_xlabel('Market Round', fontsize=12, fontweight='bold')
        ax.set_ylabel('Adoption Probability (%)', fontsize=12, fontweight='bold')
        ax.set_title('Market Adoption Convergence', fontsize=14, fontweight='bold', pad=20)
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3)
        ax.set_ylim([0, 100])

        # Add final value annotation
        if adoption:
            final_val = adoption[-1]
            ax.annotate(f'{final_val:.1f}%',
                       xy=(rounds[-1], final_val),
                       xytext=(10, 10),
                       textcoords='offset points',
                       fontsize=11,
                       fontweight='bold',
                       bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7))

        plt.tight_layout()

        # Save
        output_path = self.output_dir / filename
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"Generated adoption curve: {output_path}")
        return output_path

    def segment_breakdown(
        self,
        personas: List[Dict[str, Any]],
        filename: str,
        segment_by: str = "city_tier"
    ) -> Path:
        """
        Generate segment breakdown pie chart

        Args:
            personas: List of persona dictionaries
            filename: Output filename
            segment_by: Field to segment by (city_tier, income_band, occupation)

        Returns:
            Path to saved chart
        """
        fig, ax = plt.subplots(figsize=(10, 8))

        # Count segments
        segments = {}
        for persona in personas:
            if segment_by == "city_tier":
                value = persona.get("identity", {}).get("geo", {}).get("city_tier", "unknown")
            elif segment_by == "income_band":
                value = persona.get("identity", {}).get("income", {}).get("income_band", "unknown")
            elif segment_by == "occupation":
                value = persona.get("identity", {}).get("employment", {}).get("occupation", "unknown")
            else:
                value = "unknown"

            segments[value] = segments.get(value, 0) + 1

        # Sort by count
        sorted_segments = sorted(segments.items(), key=lambda x: x[1], reverse=True)
        labels = [s[0].replace("_", " ").title() for s in sorted_segments]
        sizes = [s[1] for s in sorted_segments]
        percentages = [s / sum(sizes) * 100 for s in sizes]

        # Colors
        colors = sns.color_palette("husl", len(labels))

        # Create pie chart
        wedges, texts, autotexts = ax.pie(
            sizes,
            labels=labels,
            autopct='%1.1f%%',
            startangle=90,
            colors=colors,
            textprops={'fontsize': 10, 'weight': 'bold'}
        )

        # Style autopct
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(10)
            autotext.set_weight('bold')

        ax.set_title(f'Persona Distribution by {segment_by.replace("_", " ").title()}',
                    fontsize=14, fontweight='bold', pad=20)

        plt.tight_layout()

        # Save
        output_path = self.output_dir / filename
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"Generated segment breakdown: {output_path}")
        return output_path

    def top_segments_bar(
        self,
        market_data: Dict[str, Any],
        personas: List[Dict[str, Any]],
        filename: str,
        top_n: int = 5
    ) -> Path:
        """
        Generate bar chart of top segments by adoption

        Args:
            market_data: Market simulation result
            personas: List of personas
            filename: Output filename
            top_n: Number of top segments to show

        Returns:
            Path to saved chart
        """
        fig, ax = plt.subplots(figsize=(12, 6))

        # Calculate adoption by segment
        final_votes = [v for v in market_data.get("all_votes", [])
                      if v["round"] == market_data.get("rounds", 1)]

        segment_adoption = {}
        segment_counts = {}

        for vote in final_votes:
            persona_id = vote["persona_id"]
            persona = next((p for p in personas if p["persona_id"] == persona_id), None)

            if persona:
                tier = persona.get("identity", {}).get("geo", {}).get("city_tier", "unknown")
                income = persona.get("identity", {}).get("income", {}).get("income_band", "unknown")
                segment = f"{tier.replace('_', ' ').title()} - {income.replace('_', ' ').title()}"

                adoption = vote["vote"]["adoption_prob"]
                segment_adoption[segment] = segment_adoption.get(segment, []) + [adoption]
                segment_counts[segment] = segment_counts.get(segment, 0) + 1

        # Calculate average adoption per segment
        segment_avg = {seg: np.mean(vals) * 100
                      for seg, vals in segment_adoption.items()
                      if len(vals) >= 3}  # Only segments with 3+ personas

        # Get top N
        top_segments = sorted(segment_avg.items(), key=lambda x: x[1], reverse=True)[:top_n]

        # Handle empty case
        if not top_segments:
            logger.warning("No segments with enough data points")
            # Create empty chart with message
            ax.text(0.5, 0.5, 'Insufficient data for segment analysis',
                   ha='center', va='center', fontsize=14)
            plt.tight_layout()
            output_path = self.output_dir / filename
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            return output_path

        segments = [s[0] for s in top_segments]
        adoptions = [s[1] for s in top_segments]
        counts = [segment_counts[s[0]] for s in top_segments]

        # Create bar chart
        bars = ax.barh(segments, adoptions, color=sns.color_palette("viridis", len(segments)))

        # Add value labels
        for i, (bar, adoption, count) in enumerate(zip(bars, adoptions, counts)):
            width = bar.get_width()
            ax.text(width + 1, bar.get_y() + bar.get_height()/2,
                   f'{adoption:.1f}% (n={count})',
                   ha='left', va='center', fontsize=10, fontweight='bold')

        # Styling
        ax.set_xlabel('Adoption Probability (%)', fontsize=12, fontweight='bold')
        ax.set_title(f'Top {top_n} Segments by Adoption', fontsize=14, fontweight='bold', pad=20)
        ax.set_xlim([0, max(adoptions) * 1.15])
        ax.grid(axis='x', alpha=0.3)

        plt.tight_layout()

        # Save
        output_path = self.output_dir / filename
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"Generated top segments bar chart: {output_path}")
        return output_path

    def confidence_gauge(
        self,
        confidence: float,
        filename: str,
        label: str = "Prediction Confidence"
    ) -> Path:
        """
        Generate confidence gauge chart

        Args:
            confidence: Confidence value (0-1)
            filename: Output filename
            label: Label for the gauge

        Returns:
            Path to saved chart
        """
        fig, ax = plt.subplots(figsize=(8, 4), subplot_kw={'projection': 'polar'})

        # Convert to percentage
        confidence_pct = confidence * 100

        # Determine color
        if confidence_pct >= 75:
            color = '#10AC84'  # Green
            level = 'HIGH'
        elif confidence_pct >= 50:
            color = '#F79F1F'  # Orange
            level = 'MEDIUM'
        else:
            color = '#EE5A6F'  # Red
            level = 'LOW'

        # Create gauge (half circle)
        theta = np.linspace(0, np.pi, 100)
        r = np.ones(100)

        # Background
        ax.fill_between(theta, 0, r, alpha=0.2, color='gray')

        # Confidence fill
        confidence_theta = np.linspace(0, np.pi * confidence, 100)
        ax.fill_between(confidence_theta, 0, r[:len(confidence_theta)],
                       alpha=0.8, color=color)

        # Styling
        ax.set_ylim([0, 1])
        ax.set_theta_direction(-1)
        ax.set_theta_offset(np.pi / 2)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines['polar'].set_visible(False)

        # Add text
        ax.text(np.pi/2, 0.5, f'{confidence_pct:.0f}%\n{level}',
               ha='center', va='center',
               fontsize=20, fontweight='bold', color=color)

        ax.set_title(label, fontsize=14, fontweight='bold', pad=20)

        plt.tight_layout()

        # Save
        output_path = self.output_dir / filename
        plt.savefig(output_path, dpi=300, bbox_inches='tight', transparent=True)
        plt.close()

        logger.info(f"Generated confidence gauge: {output_path}")
        return output_path

    def risk_matrix(
        self,
        risks: List[Dict[str, Any]],
        filename: str
    ) -> Path:
        """
        Generate risk matrix (impact vs probability)

        Args:
            risks: List of risk dictionaries with 'name', 'probability', 'impact'
            filename: Output filename

        Returns:
            Path to saved chart
        """
        fig, ax = plt.subplots(figsize=(10, 8))

        # Extract data
        probabilities = [r.get('probability', 0.5) * 100 for r in risks]
        impacts = [r.get('impact', 0.5) * 100 for r in risks]
        names = [r.get('name', 'Unknown Risk') for r in risks]

        # Scatter plot
        scatter = ax.scatter(probabilities, impacts, s=500, alpha=0.6,
                           c=range(len(risks)), cmap='RdYlGn_r', edgecolors='black', linewidth=2)

        # Add labels
        for i, name in enumerate(names):
            ax.annotate(name, (probabilities[i], impacts[i]),
                       ha='center', va='center', fontsize=9, fontweight='bold')

        # Quadrant lines
        ax.axhline(y=50, color='gray', linestyle='--', alpha=0.5)
        ax.axvline(x=50, color='gray', linestyle='--', alpha=0.5)

        # Quadrant labels
        ax.text(25, 75, 'Monitor', ha='center', fontsize=12, alpha=0.5, style='italic')
        ax.text(75, 75, 'Mitigate', ha='center', fontsize=12, alpha=0.5, style='italic')
        ax.text(25, 25, 'Accept', ha='center', fontsize=12, alpha=0.5, style='italic')
        ax.text(75, 25, 'Watch', ha='center', fontsize=12, alpha=0.5, style='italic')

        # Styling
        ax.set_xlabel('Probability (%)', fontsize=12, fontweight='bold')
        ax.set_ylabel('Impact (%)', fontsize=12, fontweight='bold')
        ax.set_title('Risk Matrix', fontsize=14, fontweight='bold', pad=20)
        ax.set_xlim([0, 100])
        ax.set_ylim([0, 100])
        ax.grid(True, alpha=0.3)

        plt.tight_layout()

        # Save
        output_path = self.output_dir / filename
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()

        logger.info(f"Generated risk matrix: {output_path}")
        return output_path

    def generate_all_charts(
        self,
        market_data: Dict[str, Any],
        personas: List[Dict[str, Any]],
        prefix: str = ""
    ) -> Dict[str, Path]:
        """
        Generate all charts for a market report

        Args:
            market_data: Market simulation result
            personas: List of personas
            prefix: Prefix for filenames

        Returns:
            Dictionary of chart type to file path
        """
        charts = {}

        try:
            # Adoption curve
            charts['adoption_curve'] = self.adoption_curve(
                market_data,
                f"{prefix}adoption_curve.png",
                bayesian='bayesian_prediction' in market_data
            )

            # Segment breakdowns
            charts['tier_breakdown'] = self.segment_breakdown(
                personas,
                f"{prefix}tier_breakdown.png",
                segment_by="city_tier"
            )

            charts['income_breakdown'] = self.segment_breakdown(
                personas,
                f"{prefix}income_breakdown.png",
                segment_by="income_band"
            )

            # Top segments
            charts['top_segments'] = self.top_segments_bar(
                market_data,
                personas,
                f"{prefix}top_segments.png"
            )

            # Confidence gauge (if Bayesian data available)
            if 'bayesian_prediction' in market_data:
                confidence = market_data['bayesian_prediction'].get('confidence', 0.5)
                charts['confidence_gauge'] = self.confidence_gauge(
                    confidence,
                    f"{prefix}confidence_gauge.png"
                )

            logger.info(f"Generated {len(charts)} charts")

        except Exception as e:
            logger.error(f"Error generating charts: {e}", exc_info=True)

        return charts
