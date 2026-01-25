#!/usr/bin/env python3
"""
Market Intelligence CLI
Analyze real products and calibrate simulations with market data

Usage:
    # Analyze a real product
    python3 scripts/market_intelligence.py analyze \
        --product "ChatGPT" \
        --market "India"

    # Compare our simulation with real product
    python3 scripts/market_intelligence.py compare \
        --simulation results/bayesian/market.json \
        --real-product "ChatGPT"

    # Extract market priors from multiple products
    python3 scripts/market_intelligence.py extract-priors \
        --products "ChatGPT,Swiggy,Paytm,WhatsApp" \
        --market "India" \
        --category "Technology"

    # Calibrate simulation config
    python3 scripts/market_intelligence.py calibrate \
        --priors-file data/market_priors.json \
        --output config/calibrated_config.yaml

    # Full competitive analysis
    python3 scripts/market_intelligence.py competitive \
        --category "AI Chatbot" \
        --market "India" \
        --our-features "multilingual,voice,context-aware"
"""

import argparse
import json
import sys
from pathlib import Path
from typing import List
import yaml

sys.path.append(str(Path(__file__).parent.parent))

from src.intelligence import MarketAnalyzer, CompetitiveIntel, PriorCalibrator
from src.core.logger import get_logger

logger = get_logger(__name__)


def analyze_product(args):
    """Analyze a real product"""
    print(f"\n{'='*70}")
    print(f"🔍 Analyzing: {args.product} in {args.market}")
    print(f"{'='*70}\n")

    analyzer = MarketAnalyzer(api_key=args.api_key)
    result = analyzer.analyze_product(
        product_name=args.product,
        market=args.market,
        category=args.category,
        include_competitors=not args.no_competitors
    )

    # Display results
    print("📊 ADOPTION ANALYSIS")
    print("-" * 70)
    adoption = result.get('adoption_estimate', {})
    print(f"  Base Adoption:      {adoption.get('base', 0)*100:.1f}%")
    print(f"  Optimistic:         {adoption.get('optimistic', 0)*100:.1f}%")
    print(f"  Pessimistic:        {adoption.get('pessimistic', 0)*100:.1f}%")
    print(f"  Confidence:         {adoption.get('confidence', 'UNKNOWN')}")

    print("\n📈 MARKET SIZE")
    print("-" * 70)
    market_size = result.get('market_size', {})
    print(f"  TAM:                {market_size.get('total_addressable_market', 0):,} {market_size.get('units', 'users')}")
    print(f"  Active Users:       {market_size.get('active_users', 0):,}")

    print("\n⏱️  TIMELINE")
    print("-" * 70)
    timeline = result.get('timeline', {})
    print(f"  Launch Year:        {timeline.get('launch_year', 'N/A')}")
    print(f"  To 10% Adoption:    {timeline.get('months_to_10_percent', 'N/A')} months")
    print(f"  To 25% Adoption:    {timeline.get('months_to_25_percent', 'N/A')} months")
    print(f"  Maturity Stage:     {timeline.get('current_maturity', 'N/A')}")

    print("\n🎯 TOP SEGMENTS")
    print("-" * 70)
    segments = result.get('segments', [])[:5]
    for i, seg in enumerate(segments, 1):
        print(f"  {i}. {seg.get('name', 'Unknown')}: {seg.get('adoption_rate', 0)*100:.1f}% "
              f"({seg.get('market_size', 0):,} users)")

    print("\n✅ SUCCESS FACTORS")
    print("-" * 70)
    factors = result.get('success_factors', [])[:5]
    for factor in factors:
        print(f"  • [{factor.get('impact', 'MEDIUM'):>6}] {factor.get('factor', 'N/A')}")

    print("\n🚧 BARRIERS")
    print("-" * 70)
    barriers = result.get('barriers', [])[:5]
    for barrier in barriers:
        print(f"  • [{barrier.get('severity', 'MEDIUM'):>6}] {barrier.get('barrier', 'N/A')}")

    if not args.no_competitors and 'competitors' in result:
        print("\n🏢 COMPETITORS")
        print("-" * 70)
        competitors = result.get('competitors', [])[:5]
        for comp in competitors:
            print(f"  • {comp.get('name', 'N/A')}: {comp.get('market_share', 0)*100:.1f}% market share")

    # Save results
    if args.output:
        output_file = Path(args.output)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"\n💾 Results saved to: {output_file}")

    print(f"\n{'='*70}\n")


def compare_simulation(args):
    """Compare simulation with real product"""
    print(f"\n{'='*70}")
    print(f"📊 Comparing Simulation vs Reality")
    print(f"{'='*70}\n")

    # Load simulation result
    with open(args.simulation, 'r') as f:
        simulation = json.load(f)

    print(f"Our Product:        {simulation.get('product', 'Unknown')}")
    print(f"Real Comparison:    {args.real_product}")
    print(f"Market:             {args.market}\n")

    # Run comparison
    analyzer = MarketAnalyzer(api_key=args.api_key)
    comparison = analyzer.compare_with_simulation(
        simulation_result=simulation,
        real_product=args.real_product,
        market=args.market
    )

    # Display results
    print("🎯 PREDICTION COMPARISON")
    print("-" * 70)
    print(f"  Our Prediction:     {comparison['our_prediction']:.1f}%")
    print(f"  Real Adoption:      {comparison['real_adoption']:.1f}%")
    print(f"  Error:              {comparison['error_percentage']:.1f}%")
    print(f"  Accuracy:           {comparison['accuracy']:.1f}%")
    print(f"  Grade:              {comparison['comparison_grade']}")

    print("\n🔧 CALIBRATION RECOMMENDATIONS")
    print("-" * 70)
    for i, rec in enumerate(comparison['calibration_recommendations'], 1):
        print(f"  {i}. {rec}")

    # Save comparison
    if args.output:
        output_file = Path(args.output)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w') as f:
            json.dump(comparison, f, indent=2)
        print(f"\n💾 Comparison saved to: {output_file}")

    print(f"\n{'='*70}\n")


def extract_priors(args):
    """Extract market priors from multiple products"""
    print(f"\n{'='*70}")
    print(f"🧬 Extracting Market Priors")
    print(f"{'='*70}\n")

    products = [p.strip() for p in args.products.split(',')]
    print(f"Products to analyze: {', '.join(products)}")
    print(f"Market:              {args.market}")
    print(f"Category:            {args.category}\n")

    # Extract priors
    analyzer = MarketAnalyzer(api_key=args.api_key)
    priors = analyzer.extract_market_priors(
        products=products,
        market=args.market,
        category=args.category
    )

    # Display results
    print("📊 EXTRACTED PRIORS")
    print("-" * 70)
    print(f"  Base Adoption:      {priors['base_adoption_rate']*100:.1f}%")
    print(f"  Variance (σ):       {priors['adoption_variance']:.3f}")
    print(f"  Confidence Adj:     {priors['confidence_adjustment']:.2f}")
    print(f"  Products Analyzed:  {priors['products_analyzed']}")

    print("\n🎯 SEGMENT PRIORS")
    print("-" * 70)
    segment_priors = priors.get('segment_priors', {})
    for segment, rate in sorted(segment_priors.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {segment:25s} {rate*100:6.1f}%")

    print("\n⏱️  TIMELINE PRIORS")
    print("-" * 70)
    timeline = priors.get('timeline_priors', {})
    print(f"  Avg to 10%:         {timeline.get('avg_months_to_10_percent', 0):.0f} months")
    print(f"  Min to 10%:         {timeline.get('min_months', 0):.0f} months")
    print(f"  Max to 10%:         {timeline.get('max_months', 0):.0f} months")

    print("\n✅ SUCCESS FACTORS")
    print("-" * 70)
    factors = priors.get('success_factor_priors', [])[:10]
    for factor in factors:
        print(f"  • {factor.get('factor', 'N/A'):30s} "
              f"[{factor.get('typical_impact', 'MEDIUM'):>6}] "
              f"({factor.get('frequency', 0)*100:.0f}% of products)")

    # Save priors
    output_file = Path(args.output)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w') as f:
        json.dump(priors, f, indent=2)

    print(f"\n💾 Priors saved to: {output_file}")
    print(f"\n{'='*70}\n")


def calibrate_config(args):
    """Calibrate simulation config with market priors"""
    print(f"\n{'='*70}")
    print(f"🔧 Calibrating Simulation Config")
    print(f"{'='*70}\n")

    # Load market priors
    with open(args.priors_file, 'r') as f:
        priors = json.load(f)

    # Load current config (or use default)
    if args.config:
        with open(args.config, 'r') as f:
            current_config = yaml.safe_load(f)
    else:
        current_config = {
            'base_adoption_rate': 0.5,
            'adoption_variance': 0.1,
            'segment_priors': {}
        }

    print(f"Market Priors:      {args.priors_file}")
    print(f"Current Config:     {args.config or 'Default'}")
    print(f"Calibration Str:    {args.strength}\n")

    # Calibrate
    calibrator = PriorCalibrator()
    calibrator.load_market_priors(priors)
    calibrated = calibrator.calibrate_simulation_config(
        current_config=current_config,
        calibration_strength=args.strength
    )

    # Display changes
    print("📊 CALIBRATION RESULTS")
    print("-" * 70)
    print(f"  Base Adoption:")
    print(f"    Before:           {current_config.get('base_adoption_rate', 0.5)*100:.1f}%")
    print(f"    After:            {calibrated['base_adoption_rate']*100:.1f}%")
    print(f"    Change:           {(calibrated['base_adoption_rate'] - current_config.get('base_adoption_rate', 0.5))*100:+.1f}%")

    print(f"\n  Variance:")
    print(f"    Before:           {current_config.get('adoption_variance', 0.1):.3f}")
    print(f"    After:            {calibrated.get('adoption_variance', 0.1):.3f}")

    # Save calibrated config
    output_file = Path(args.output)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    if output_file.suffix == '.yaml':
        with open(output_file, 'w') as f:
            yaml.dump(calibrated, f, default_flow_style=False)
    else:
        with open(output_file, 'w') as f:
            json.dump(calibrated, f, indent=2)

    print(f"\n💾 Calibrated config saved to: {output_file}")
    print(f"\n{'='*70}\n")


def competitive_analysis(args):
    """Run competitive analysis"""
    print(f"\n{'='*70}")
    print(f"🏢 Competitive Landscape Analysis")
    print(f"{'='*70}\n")

    intel = CompetitiveIntel(api_key=args.api_key)

    # Analyze landscape
    print("Analyzing competitive landscape...\n")
    landscape = intel.analyze_landscape(
        product_category=args.category,
        market=args.market,
        include_pricing=not args.no_pricing,
        include_features=not args.no_features
    )

    # Display market overview
    print("📊 MARKET OVERVIEW")
    print("-" * 70)
    overview = landscape.get('market_overview', {})
    print(f"  Market Size:        {overview.get('market_size', 0):,}")
    print(f"  Growth Rate:        {overview.get('growth_rate', 0):.1f}%")
    print(f"  Maturity:           {overview.get('maturity', 'N/A')}")
    print(f"  Concentration:      {overview.get('concentration', 'N/A')}")

    print("\n🏆 MARKET LEADERS")
    print("-" * 70)
    leaders = landscape.get('market_leaders', [])[:5]
    for i, leader in enumerate(leaders, 1):
        print(f"  {i}. {leader.get('name', 'N/A'):20s} ({leader.get('market_share', 0)*100:.1f}%)")
        print(f"     Positioning: {leader.get('positioning', 'N/A')}")
        print(f"     Strengths:   {', '.join(leader.get('strengths', [])[:3])}")
        print()

    # Find market gaps
    if args.our_features:
        features = [f.strip() for f in args.our_features.split(',')]
        print("🔍 MARKET GAPS ANALYSIS")
        print("-" * 70)

        gaps = intel.find_market_gaps(
            product_category=args.category,
            market=args.market,
            our_features=features
        )

        print("\n💡 UNMET NEEDS")
        for i, need in enumerate(gaps.get('unmet_needs', [])[:5], 1):
            print(f"  {i}. [{need.get('severity', 'MEDIUM'):>6}] {need.get('need', 'N/A')}")
            print(f"     Market Size: {need.get('market_size', 'Unknown')}")

        print("\n🎯 UNDERSERVED SEGMENTS")
        for i, seg in enumerate(gaps.get('underserved_segments', [])[:5], 1):
            print(f"  {i}. {seg.get('segment', 'N/A')} ({seg.get('size', 0):,} users)")
            print(f"     Why: {seg.get('why_underserved', 'N/A')}")

        if 'blue_ocean_potential' in gaps:
            ocean = gaps['blue_ocean_potential']
            print("\n🌊 BLUE OCEAN OPPORTUNITY")
            print(f"  Untapped Space:     {ocean.get('untapped_space', 'N/A')}")
            print(f"  Market Size:        {ocean.get('estimated_market_size', 0):,}")
            print(f"  Time to Dominance:  {ocean.get('time_to_market_dominance', 'N/A')}")

    # Save results
    if args.output:
        output_file = Path(args.output)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        full_report = {
            'landscape': landscape,
            'gaps': gaps if args.our_features else None
        }
        with open(output_file, 'w') as f:
            json.dump(full_report, f, indent=2)
        print(f"\n💾 Analysis saved to: {output_file}")

    print(f"\n{'='*70}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Market Intelligence with Claude API",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '--api-key',
        type=str,
        default=None,
        help="Anthropic API key (or set ANTHROPIC_API_KEY env var)"
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to run')

    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze a real product')
    analyze_parser.add_argument('--product', type=str, required=True, help='Product name')
    analyze_parser.add_argument('--market', type=str, default='India', help='Market')
    analyze_parser.add_argument('--category', type=str, default='Technology', help='Category')
    analyze_parser.add_argument('--no-competitors', action='store_true', help='Skip competitor analysis')
    analyze_parser.add_argument('--output', type=str, help='Output file')

    # Compare command
    compare_parser = subparsers.add_parser('compare', help='Compare simulation with reality')
    compare_parser.add_argument('--simulation', type=str, required=True, help='Simulation result file')
    compare_parser.add_argument('--real-product', type=str, required=True, help='Real product to compare')
    compare_parser.add_argument('--market', type=str, default='India', help='Market')
    compare_parser.add_argument('--output', type=str, help='Output file')

    # Extract priors command
    priors_parser = subparsers.add_parser('extract-priors', help='Extract market priors')
    priors_parser.add_argument('--products', type=str, required=True, help='Comma-separated products')
    priors_parser.add_argument('--market', type=str, default='India', help='Market')
    priors_parser.add_argument('--category', type=str, default='Technology', help='Category')
    priors_parser.add_argument('--output', type=str, default='data/market_priors.json', help='Output file')

    # Calibrate command
    calibrate_parser = subparsers.add_parser('calibrate', help='Calibrate simulation config')
    calibrate_parser.add_argument('--priors-file', type=str, required=True, help='Market priors file')
    calibrate_parser.add_argument('--config', type=str, help='Current config file')
    calibrate_parser.add_argument('--strength', type=float, default=0.7, help='Calibration strength (0-1)')
    calibrate_parser.add_argument('--output', type=str, default='config/calibrated_config.yaml', help='Output file')

    # Competitive command
    comp_parser = subparsers.add_parser('competitive', help='Competitive landscape analysis')
    comp_parser.add_argument('--category', type=str, required=True, help='Product category')
    comp_parser.add_argument('--market', type=str, default='India', help='Market')
    comp_parser.add_argument('--our-features', type=str, help='Our features (comma-separated)')
    comp_parser.add_argument('--no-pricing', action='store_true', help='Skip pricing analysis')
    comp_parser.add_argument('--no-features', action='store_true', help='Skip feature analysis')
    comp_parser.add_argument('--output', type=str, help='Output file')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    try:
        if args.command == 'analyze':
            analyze_product(args)
        elif args.command == 'compare':
            compare_simulation(args)
        elif args.command == 'extract-priors':
            extract_priors(args)
        elif args.command == 'calibrate':
            calibrate_config(args)
        elif args.command == 'competitive':
            competitive_analysis(args)

        return 0

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        return 1
    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.error("Market intelligence failed", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
