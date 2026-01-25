#!/usr/bin/env python3
"""
Report Generator CLI
Generate PDF reports from market simulation results

Usage:
    # Executive summary (1-page)
    python3 scripts/generate_report.py \
        --market-file results/bayesian/bayesian_market_20260125.json \
        --personas-dir data/production_personas \
        --template executive \
        --output reports/executive_summary.pdf

    # Detailed analysis (50-60 pages)
    python3 scripts/generate_report.py \
        --market-file results/bayesian/bayesian_market_20260125.json \
        --personas-dir data/production_personas \
        --template detailed \
        --output reports/detailed_analysis.pdf
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from src.reports import ReportGenerator
from src.core.logger import get_logger

logger = get_logger(__name__)


def load_market_data(filepath: Path) -> dict:
    """Load market simulation data from JSON"""
    with open(filepath, 'r') as f:
        return json.load(f)


def load_personas(personas_dir: Path, limit: int = None) -> list:
    """Load personas from directory"""
    personas = []
    persona_files = sorted(personas_dir.glob("IN-PER-*.json"))

    if limit:
        persona_files = persona_files[:limit]

    for pfile in persona_files:
        with open(pfile, 'r') as f:
            personas.append(json.load(f))

    return personas


def main():
    parser = argparse.ArgumentParser(
        description="Generate PDF reports from market simulation results",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate executive summary
  python3 scripts/generate_report.py \\
      --market-file results/bayesian/market_20260125.json \\
      --template executive

  # Generate detailed report
  python3 scripts/generate_report.py \\
      --market-file results/bayesian/market_20260125.json \\
      --template detailed \\
      --output reports/my_report.pdf

  # Use specific personas
  python3 scripts/generate_report.py \\
      --market-file results/bayesian/market_20260125.json \\
      --personas-dir data/my_personas \\
      --template executive
        """
    )

    parser.add_argument(
        "--market-file",
        type=str,
        required=True,
        help="Path to market simulation JSON file"
    )

    parser.add_argument(
        "--personas-dir",
        type=str,
        default="data/production_personas",
        help="Directory containing persona JSON files (default: data/production_personas)"
    )

    parser.add_argument(
        "--template",
        type=str,
        choices=["executive", "detailed"],
        default="executive",
        help="Report template: executive (1-page) or detailed (50-60 pages)"
    )

    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output PDF filename (default: auto-generated)"
    )

    parser.add_argument(
        "--output-dir",
        type=str,
        default="reports",
        help="Output directory (default: reports)"
    )

    parser.add_argument(
        "--max-personas",
        type=int,
        default=None,
        help="Maximum personas to load (default: all)"
    )

    args = parser.parse_args()

    try:
        print("\n📊 AIpersona Report Generator")
        print("=" * 70)

        # Load market data
        market_file = Path(args.market_file)
        if not market_file.exists():
            print(f"❌ Error: Market file not found: {market_file}")
            sys.exit(1)

        print(f"\n📂 Loading market data: {market_file.name}")
        market_data = load_market_data(market_file)

        # Load personas
        personas_dir = Path(args.personas_dir)
        if not personas_dir.exists():
            print(f"❌ Error: Personas directory not found: {personas_dir}")
            sys.exit(1)

        print(f"👥 Loading personas from: {personas_dir}")
        personas = load_personas(personas_dir, limit=args.max_personas)
        print(f"   Loaded: {len(personas)} personas")

        # Determine output filename
        if args.output:
            output_filename = args.output
        else:
            market_id = market_data.get('market_id', 'unknown')
            output_filename = f"{args.template}_report_{market_id}.pdf"

        # Generate report
        print(f"\n🎨 Generating {args.template} report...")
        print(f"   Template: {args.template}")
        print(f"   Output: {output_filename}")

        generator = ReportGenerator(output_dir=args.output_dir)

        if args.template == "executive":
            output_path = generator.generate_executive_report(
                market_data,
                personas,
                output_filename
            )
        else:
            output_path = generator.generate_detailed_report(
                market_data,
                personas,
                output_filename
            )

        print(f"\n{'=' * 70}")
        print(f"✅ REPORT GENERATED")
        print(f"{'=' * 70}\n")

        print(f"Output File:     {output_path}")
        print(f"File Size:       {output_path.stat().st_size / 1024:.1f} KB")
        print(f"Template:        {args.template}")
        print(f"Market Data:     {market_file.name}")
        print(f"Personas Used:   {len(personas)}")

        # Print key findings
        is_bayesian = 'bayesian_prediction' in market_data
        if is_bayesian:
            pred = market_data['bayesian_prediction']
            adoption = pred['adoption_probability'] * 100
            confidence = pred.get('confidence_label', 'MEDIUM')
            print(f"\nKey Findings:")
            print(f"  Adoption:      {adoption:.1f}%")
            print(f"  Confidence:    {confidence}")
            print(f"  Scenarios:")
            print(f"    Optimistic:  {pred['scenarios']['optimistic']*100:.1f}%")
            print(f"    Base:        {pred['scenarios']['base']*100:.1f}%")
            print(f"    Pessimistic: {pred['scenarios']['pessimistic']*100:.1f}%")
        else:
            adoption = market_data['final_prediction']['adoption_probability'] * 100
            print(f"\nKey Finding:")
            print(f"  Adoption:      {adoption:.1f}%")

        print(f"\n📊 Open the PDF to view full analysis!\n")

    except KeyboardInterrupt:
        print("\n\n⚠️  Report generation interrupted by user")
        sys.exit(1)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.error("Report generation failed", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
