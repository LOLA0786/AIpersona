#!/usr/bin/env python3
"""
Bayesian Market Runner v3.0 - Run market predictions with uncertainty quantification
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from src.bayesian.bayesian_simulator import BayesianMarketSimulator


def main():
    parser = argparse.ArgumentParser(
        description="Run Bayesian prediction market with confidence intervals"
    )

    parser.add_argument(
        "--product",
        type=str,
        required=True,
        help="Product or feature to test (e.g., 'UPI credit line: 0%% for 30 days')"
    )

    parser.add_argument(
        "--target",
        type=str,
        default="all",
        help="Target segment: all, tier_1, tier_2, tier_3 (default: all)"
    )

    parser.add_argument(
        "--rounds",
        type=int,
        default=7,
        help="Number of market rounds (default: 7)"
    )

    parser.add_argument(
        "--personas",
        type=int,
        default=None,
        help="Limit number of personas (default: all)"
    )

    parser.add_argument(
        "--personas-dir",
        type=str,
        default="data/personas",
        help="Directory containing personas (default: data/personas)"
    )

    parser.add_argument(
        "--output",
        type=str,
        default="results/bayesian",
        help="Output directory (default: results/bayesian)"
    )

    args = parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n🎲 Running Bayesian Prediction Market")
    print(f"   Product: {args.product}")
    print(f"   Target: {args.target}")
    print(f"   Rounds: {args.rounds}\n")

    try:
        simulator = BayesianMarketSimulator(args.personas_dir)
        result = simulator.run_market(
            args.product,
            args.target,
            args.rounds,
            args.personas
        )

        if not result:
            print("❌ No results generated")
            sys.exit(1)

        # Save result
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        out_file = output_dir / f"bayesian_market_{ts}.json"
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        # Print summary
        pred = result["bayesian_prediction"]
        print(f"\n{'=' * 70}")
        print(f"📊 BAYESIAN PREDICTION RESULTS")
        print(f"{'=' * 70}\n")

        print(f"Adoption Probability:")
        print(f"  Base Case:       {pred['adoption_probability']:.1%}")
        print(f"  Uncertainty:     ± {pred['uncertainty'] * 100:.1f}%")
        print(f"  95% Confidence:  [{pred['confidence_interval_95'][0]:.1%}, {pred['confidence_interval_95'][1]:.1%}]\n")

        print(f"Scenarios:")
        print(f"  🚀 Optimistic:   {pred['scenarios']['optimistic']:.1%}")
        print(f"  📊 Base:         {pred['scenarios']['base']:.1%}")
        print(f"  ⚠️  Pessimistic:  {pred['scenarios']['pessimistic']:.1%}\n")

        print(f"Consensus:")
        print(f"  Divergence:      {pred['divergence']:.3f} (lower = more agreement)")
        print(f"  Consensus:       {pred['consensus_strength']:.1%}")
        print(f"  Confidence:      {pred['confidence_label']} ({pred['confidence']:.1%})\n")

        print(f"Trust:")
        print(f"  Trust Prob:      {pred['trust_probability']:.1%}\n")

        print(f"✅ Results saved: {out_file}\n")

    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
