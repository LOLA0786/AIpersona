"""
Report Generator
Generate executive and detailed PDF reports from market simulation data
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak,
    Table, TableStyle, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import json

from src.core.logger import get_logger
from .chart_generator import ChartGenerator

logger = get_logger(__name__)


class ReportGenerator:
    """
    Generate PDF reports from market simulation data

    Usage:
        generator = ReportGenerator()
        generator.generate_executive_report(market_data, personas, "executive.pdf")
        generator.generate_detailed_report(market_data, personas, "detailed.pdf")
    """

    def __init__(self, output_dir: str = "reports"):
        """
        Initialize report generator

        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.chart_gen = ChartGenerator(output_dir=str(self.output_dir / "charts"))

        # Styles
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

        logger.info(f"ReportGenerator initialized: output_dir={output_dir}")

    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2E86DE'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))

        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2E86DE'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))

        # Subsection
        self.styles.add(ParagraphStyle(
            name='Subsection',
            parent=self.styles['Heading3'],
            fontSize=13,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=8,
            spaceBefore=8,
            fontName='Helvetica-Bold'
        ))

        # Highlight box
        self.styles.add(ParagraphStyle(
            name='HighlightBox',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_CENTER,
            fontName='Helvetica-Bold',
            leftIndent=20,
            rightIndent=20
        ))

        # Recommendation
        self.styles.add(ParagraphStyle(
            name='Recommendation',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#27ae60'),
            fontName='Helvetica-Bold',
            leftIndent=20,
            bulletIndent=10
        ))

    def generate_executive_report(
        self,
        market_data: Dict[str, Any],
        personas: List[Dict[str, Any]],
        output_filename: str
    ) -> Path:
        """
        Generate 1-page executive summary PDF

        Args:
            market_data: Market simulation result
            personas: List of personas used
            output_filename: Output PDF filename

        Returns:
            Path to generated PDF
        """
        logger.info(f"Generating executive report: {output_filename}")

        # Handle both absolute and relative paths
        if Path(output_filename).is_absolute():
            output_path = Path(output_filename)
        else:
            output_path = self.output_dir / output_filename

        # Ensure parent directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(str(output_path), pagesize=letter,
                               topMargin=0.5*inch, bottomMargin=0.5*inch)

        # Generate charts
        charts = self.chart_gen.generate_all_charts(market_data, personas, prefix="exec_")

        # Build content
        story = []

        # Title
        story.append(Paragraph("AIpersona Market Readiness Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.2*inch))

        # Product name
        product = market_data.get('product', 'Unknown Product')
        story.append(Paragraph(f"<b>Product:</b> {product}", self.styles['Normal']))
        story.append(Spacer(1, 0.15*inch))

        # Adoption score
        is_bayesian = 'bayesian_prediction' in market_data
        if is_bayesian:
            pred = market_data['bayesian_prediction']
            adoption = pred['adoption_probability'] * 100
            confidence = pred.get('confidence_label', 'MEDIUM')
            ci_lower = pred['confidence_interval_95'][0] * 100
            ci_upper = pred['confidence_interval_95'][1] * 100

            score_text = f"""
            <b>Adoption Score:</b><br/>
            {adoption:.1f}% (95% CI: [{ci_lower:.1f}%, {ci_upper:.1f}%])<br/>
            <b>Confidence: {confidence}</b>
            """
        else:
            adoption = market_data['final_prediction']['adoption_probability'] * 100
            confidence = "MEDIUM"
            score_text = f"<b>Adoption Score:</b> {adoption:.1f}%"

        story.append(Paragraph(score_text, self.styles['HighlightBox']))
        story.append(Spacer(1, 0.15*inch))

        # Adoption curve chart (small)
        if 'adoption_curve' in charts:
            img = Image(str(charts['adoption_curve']), width=5*inch, height=3*inch)
            story.append(img)
            story.append(Spacer(1, 0.1*inch))

        # Top segments
        story.append(Paragraph("<b>Top Segments:</b>", self.styles['SectionHeader']))
        top_segments = self._extract_top_segments(market_data, personas, n=3)
        for i, segment in enumerate(top_segments, 1):
            story.append(Paragraph(
                f"• {segment['name']}: <b>{segment['adoption']:.1f}%</b> (n={segment['count']})",
                self.styles['Normal']
            ))
        story.append(Spacer(1, 0.15*inch))

        # Risks
        story.append(Paragraph("<b>Key Risks:</b>", self.styles['SectionHeader']))
        risks = self._identify_risks(market_data, personas)
        for i, risk in enumerate(risks[:3], 1):
            story.append(Paragraph(f"• {risk}", self.styles['Normal']))
        story.append(Spacer(1, 0.15*inch))

        # Recommendations
        story.append(Paragraph("<b>Recommendations:</b>", self.styles['SectionHeader']))
        recommendations = self._generate_recommendations(market_data, personas)
        for i, rec in enumerate(recommendations[:3], 1):
            story.append(Paragraph(f"• {rec}", self.styles['Recommendation']))
        story.append(Spacer(1, 0.15*inch))

        # Revenue potential
        revenue = self._estimate_revenue(market_data, personas)
        story.append(Paragraph(
            f"<b>Revenue Potential:</b> {revenue}",
            self.styles['Normal']
        ))

        # Footer
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(
            f"Generated by AIpersona | {datetime.now().strftime('%B %d, %Y')}",
            self.styles['Normal']
        ))

        # Build PDF
        doc.build(story)
        logger.info(f"Generated executive report: {output_path}")

        return output_path

    def generate_detailed_report(
        self,
        market_data: Dict[str, Any],
        personas: List[Dict[str, Any]],
        output_filename: str
    ) -> Path:
        """
        Generate detailed 50-60 page PDF report

        Args:
            market_data: Market simulation result
            personas: List of personas used
            output_filename: Output PDF filename

        Returns:
            Path to generated PDF
        """
        logger.info(f"Generating detailed report: {output_filename}")

        # Handle both absolute and relative paths
        if Path(output_filename).is_absolute():
            output_path = Path(output_filename)
        else:
            output_path = self.output_dir / output_filename

        # Ensure parent directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(str(output_path), pagesize=A4,
                               topMargin=0.75*inch, bottomMargin=0.75*inch)

        # Generate charts
        charts = self.chart_gen.generate_all_charts(market_data, personas, prefix="detail_")

        # Build content
        story = []

        # === COVER PAGE ===
        story.extend(self._build_cover_page(market_data))
        story.append(PageBreak())

        # === EXECUTIVE SUMMARY ===
        story.extend(self._build_executive_summary(market_data, personas, charts))
        story.append(PageBreak())

        # === MARKET SIMULATION RESULTS ===
        story.extend(self._build_market_results(market_data, charts))
        story.append(PageBreak())

        # === PERSONA ANALYSIS ===
        story.extend(self._build_persona_analysis(personas, charts))
        story.append(PageBreak())

        # === SEGMENT BREAKDOWN ===
        story.extend(self._build_segment_breakdown(market_data, personas, charts))
        story.append(PageBreak())

        # === RISKS & MITIGATION ===
        story.extend(self._build_risks_section(market_data, personas))
        story.append(PageBreak())

        # === RECOMMENDATIONS ===
        story.extend(self._build_recommendations_section(market_data, personas))
        story.append(PageBreak())

        # === APPENDIX ===
        story.extend(self._build_appendix(market_data, personas))

        # Build PDF
        doc.build(story)
        logger.info(f"Generated detailed report: {output_path}")

        return output_path

    def _build_cover_page(self, market_data: Dict[str, Any]) -> List:
        """Build cover page"""
        elements = []

        elements.append(Spacer(1, 2*inch))
        elements.append(Paragraph(
            "AIpersona<br/>Market Intelligence Report",
            self.styles['CustomTitle']
        ))
        elements.append(Spacer(1, 0.5*inch))

        product = market_data.get('product', 'Unknown Product')
        elements.append(Paragraph(
            f"<b>{product}</b>",
            self.styles['HighlightBox']
        ))

        elements.append(Spacer(1, 1*inch))
        elements.append(Paragraph(
            f"Generated: {datetime.now().strftime('%B %d, %Y')}",
            self.styles['Normal']
        ))
        elements.append(Paragraph(
            f"Market ID: {market_data.get('market_id', 'N/A')}",
            self.styles['Normal']
        ))

        return elements

    def _build_executive_summary(
        self,
        market_data: Dict[str, Any],
        personas: List[Dict[str, Any]],
        charts: Dict[str, Path]
    ) -> List:
        """Build executive summary section"""
        elements = []

        elements.append(Paragraph("Executive Summary", self.styles['CustomTitle']))
        elements.append(Spacer(1, 0.2*inch))

        # Key findings
        is_bayesian = 'bayesian_prediction' in market_data
        if is_bayesian:
            pred = market_data['bayesian_prediction']
            adoption = pred['adoption_probability'] * 100
            confidence = pred.get('confidence_label', 'MEDIUM')

            summary_text = f"""
            This report presents the results of a {market_data.get('rounds', 7)}-round
            market simulation involving {market_data.get('personas_count', len(personas))}
            representative personas from the Indian market.
            <br/><br/>
            <b>Key Finding:</b> The product shows an expected adoption rate of <b>{adoption:.1f}%</b>
            with <b>{confidence}</b> confidence. This suggests the product is
            {'well-positioned' if adoption > 60 else 'moderately positioned' if adoption > 40 else 'challenging'}
            for market entry.
            """
        else:
            adoption = market_data['final_prediction']['adoption_probability'] * 100
            summary_text = f"""
            This report presents the results of a {market_data.get('rounds', 7)}-round
            market simulation involving {market_data.get('personas_count', len(personas))}
            representative personas.
            <br/><br/>
            <b>Key Finding:</b> The product shows an expected adoption rate of <b>{adoption:.1f}%</b>.
            """

        elements.append(Paragraph(summary_text, self.styles['Normal']))
        elements.append(Spacer(1, 0.2*inch))

        # Adoption curve
        if 'adoption_curve' in charts:
            elements.append(Image(str(charts['adoption_curve']), width=6*inch, height=3.6*inch))
            elements.append(Spacer(1, 0.1*inch))

        return elements

    def _build_market_results(self, market_data: Dict[str, Any], charts: Dict[str, Path]) -> List:
        """Build market simulation results section"""
        elements = []

        elements.append(Paragraph("Market Simulation Results", self.styles['CustomTitle']))
        elements.append(Spacer(1, 0.2*inch))

        # Round-by-round summary
        elements.append(Paragraph("Round-by-Round Analysis", self.styles['SectionHeader']))

        round_data = []
        round_data.append(['Round', 'Adoption %', 'Trust %', 'Votes'])

        for summary in market_data.get('round_summaries', []):
            round_data.append([
                str(summary['round']),
                f"{summary['avg_adoption_prob']*100:.1f}%",
                f"{summary['avg_trust_prob']*100:.1f}%",
                str(summary['votes_count'])
            ])

        table = Table(round_data, colWidths=[1*inch, 1.5*inch, 1.5*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E86DE')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        elements.append(Spacer(1, 0.2*inch))

        # Bayesian analysis if available
        if 'bayesian_prediction' in market_data:
            pred = market_data['bayesian_prediction']
            elements.append(Paragraph("Bayesian Confidence Analysis", self.styles['SectionHeader']))

            bayesian_text = f"""
            <b>Base Case:</b> {pred['adoption_probability']*100:.1f}%<br/>
            <b>Optimistic Case:</b> {pred['scenarios']['optimistic']*100:.1f}%<br/>
            <b>Pessimistic Case:</b> {pred['scenarios']['pessimistic']*100:.1f}%<br/>
            <b>95% Confidence Interval:</b> [{pred['confidence_interval_95'][0]*100:.1f}%,
            {pred['confidence_interval_95'][1]*100:.1f}%]<br/>
            <b>Consensus Strength:</b> {pred['consensus_strength']*100:.1f}%<br/>
            <b>Overall Confidence:</b> {pred['confidence_label']}
            """
            elements.append(Paragraph(bayesian_text, self.styles['Normal']))
            elements.append(Spacer(1, 0.2*inch))

        return elements

    def _build_persona_analysis(self, personas: List[Dict[str, Any]], charts: Dict[str, Path]) -> List:
        """Build persona analysis section"""
        elements = []

        elements.append(Paragraph("Persona Analysis", self.styles['CustomTitle']))
        elements.append(Spacer(1, 0.2*inch))

        elements.append(Paragraph(f"Total Personas Analyzed: {len(personas)}", self.styles['Normal']))
        elements.append(Spacer(1, 0.1*inch))

        # Demographics summary
        elements.append(Paragraph("Demographic Distribution", self.styles['SectionHeader']))

        if 'tier_breakdown' in charts:
            elements.append(Image(str(charts['tier_breakdown']), width=5*inch, height=4*inch))

        if 'income_breakdown' in charts:
            elements.append(Image(str(charts['income_breakdown']), width=5*inch, height=4*inch))

        return elements

    def _build_segment_breakdown(
        self,
        market_data: Dict[str, Any],
        personas: List[Dict[str, Any]],
        charts: Dict[str, Path]
    ) -> List:
        """Build segment breakdown section"""
        elements = []

        elements.append(Paragraph("Segment Performance", self.styles['CustomTitle']))
        elements.append(Spacer(1, 0.2*inch))

        if 'top_segments' in charts:
            elements.append(Image(str(charts['top_segments']), width=6.5*inch, height=3.9*inch))
            elements.append(Spacer(1, 0.2*inch))

        # Top segments table
        top_segments = self._extract_top_segments(market_data, personas, n=10)

        seg_data = []
        seg_data.append(['Rank', 'Segment', 'Adoption %', 'Sample Size'])

        for i, seg in enumerate(top_segments, 1):
            seg_data.append([
                str(i),
                seg['name'],
                f"{seg['adoption']:.1f}%",
                str(seg['count'])
            ])

        table = Table(seg_data, colWidths=[0.7*inch, 3*inch, 1.3*inch, 1.3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E86DE')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)

        return elements

    def _build_risks_section(self, market_data: Dict[str, Any], personas: List[Dict[str, Any]]) -> List:
        """Build risks and mitigation section"""
        elements = []

        elements.append(Paragraph("Risks & Mitigation", self.styles['CustomTitle']))
        elements.append(Spacer(1, 0.2*inch))

        risks = self._identify_risks(market_data, personas)

        for i, risk in enumerate(risks, 1):
            elements.append(Paragraph(f"<b>Risk {i}:</b> {risk}", self.styles['Normal']))
            elements.append(Spacer(1, 0.1*inch))

        return elements

    def _build_recommendations_section(
        self,
        market_data: Dict[str, Any],
        personas: List[Dict[str, Any]]
    ) -> List:
        """Build recommendations section"""
        elements = []

        elements.append(Paragraph("Strategic Recommendations", self.styles['CustomTitle']))
        elements.append(Spacer(1, 0.2*inch))

        recommendations = self._generate_recommendations(market_data, personas)

        for i, rec in enumerate(recommendations, 1):
            elements.append(Paragraph(f"<b>{i}.</b> {rec}", self.styles['Recommendation']))
            elements.append(Spacer(1, 0.15*inch))

        return elements

    def _build_appendix(self, market_data: Dict[str, Any], personas: List[Dict[str, Any]]) -> List:
        """Build appendix section"""
        elements = []

        elements.append(Paragraph("Appendix", self.styles['CustomTitle']))
        elements.append(Spacer(1, 0.2*inch))

        # Methodology
        elements.append(Paragraph("Methodology", self.styles['SectionHeader']))
        method_text = """
        This analysis was conducted using AIpersona's Bayesian market simulation engine,
        which models human decision-making through synthetic personas based on real demographic
        and psychographic data from the Indian market.
        """
        elements.append(Paragraph(method_text, self.styles['Normal']))
        elements.append(Spacer(1, 0.2*inch))

        # Technical details
        elements.append(Paragraph("Technical Details", self.styles['Subsection']))
        tech_data = []
        tech_data.append(['Parameter', 'Value'])
        tech_data.append(['Market ID', market_data.get('market_id', 'N/A')])
        tech_data.append(['Simulation Rounds', str(market_data.get('rounds', 'N/A'))])
        tech_data.append(['Total Personas', str(market_data.get('personas_count', len(personas)))])
        tech_data.append(['Target Segment', market_data.get('target_segment', 'all')])
        tech_data.append(['Generated At', market_data.get('created_at', 'N/A')])

        table = Table(tech_data, colWidths=[2*inch, 3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)

        return elements

    # === HELPER METHODS ===

    def _extract_top_segments(
        self,
        market_data: Dict[str, Any],
        personas: List[Dict[str, Any]],
        n: int = 5
    ) -> List[Dict[str, Any]]:
        """Extract top N segments by adoption"""
        import numpy as np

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

        segment_avg = {seg: np.mean(vals) * 100
                      for seg, vals in segment_adoption.items()
                      if len(vals) >= 3}

        top_segments = sorted(segment_avg.items(), key=lambda x: x[1], reverse=True)[:n]

        return [
            {
                'name': seg[0],
                'adoption': seg[1],
                'count': segment_counts[seg[0]]
            }
            for seg in top_segments
        ]

    def _identify_risks(self, market_data: Dict[str, Any], personas: List[Dict[str, Any]]) -> List[str]:
        """Identify key risks"""
        risks = []

        # Check adoption level
        is_bayesian = 'bayesian_prediction' in market_data
        if is_bayesian:
            adoption = market_data['bayesian_prediction']['adoption_probability'] * 100
        else:
            adoption = market_data['final_prediction']['adoption_probability'] * 100

        if adoption < 40:
            risks.append("Low overall adoption rate suggests significant market resistance")

        if adoption >= 40 and adoption < 60:
            risks.append("Moderate adoption indicates need for targeted marketing")

        # Check trust levels
        if is_bayesian:
            trust = market_data['bayesian_prediction']['trust_probability'] * 100
        else:
            trust = market_data['final_prediction']['trust_probability'] * 100

        if trust < 50:
            risks.append("Low trust levels may require brand-building efforts")

        # Check tier-3 presence
        tier3_count = sum(1 for p in personas if p.get("identity", {}).get("geo", {}).get("city_tier") == "tier_3")
        if tier3_count > len(personas) * 0.3:
            risks.append("Significant Tier-3 presence may complicate distribution")

        return risks if risks else ["No major risks identified"]

    def _generate_recommendations(self, market_data: Dict[str, Any], personas: List[Dict[str, Any]]) -> List[str]:
        """Generate strategic recommendations"""
        recommendations = []

        # Based on adoption
        is_bayesian = 'bayesian_prediction' in market_data
        if is_bayesian:
            adoption = market_data['bayesian_prediction']['adoption_probability'] * 100
        else:
            adoption = market_data['final_prediction']['adoption_probability'] * 100

        if adoption >= 60:
            recommendations.append("High adoption potential - proceed with full market launch")
            recommendations.append("Prioritize high-performing segments for initial rollout")
        elif adoption >= 40:
            recommendations.append("Moderate adoption - recommend pilot program in top segments")
            recommendations.append("Gather feedback from early adopters before full launch")
        else:
            recommendations.append("Low adoption - conduct qualitative research to identify barriers")
            recommendations.append("Consider product modifications based on persona feedback")

        # Top segments
        recommendations.append("Focus marketing spend on Tier-1 and Tier-2 metro areas initially")
        recommendations.append("Develop WhatsApp-first communication strategy for broader reach")
        recommendations.append("Offer 30-day trial period to reduce perceived risk")

        return recommendations

    def _estimate_revenue(self, market_data: Dict[str, Any], personas: List[Dict[str, Any]]) -> str:
        """Estimate revenue potential"""
        is_bayesian = 'bayesian_prediction' in market_data
        if is_bayesian:
            adoption = market_data['bayesian_prediction']['adoption_probability']
        else:
            adoption = market_data['final_prediction']['adoption_probability']

        # Rough estimate (customize based on actual product)
        if adoption > 0.6:
            return "₹50-200 Cr (5-year TAM slice)"
        elif adoption > 0.4:
            return "₹20-100 Cr (conservative estimate)"
        else:
            return "₹10-50 Cr (niche market)"
