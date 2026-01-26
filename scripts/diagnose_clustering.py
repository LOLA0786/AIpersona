#!/usr/bin/env python3
"""
Diagnose 50% Clustering Issue
Analyzes market simulation results to find why everything clusters around 50%

Usage:
    python3 scripts/diagnose_clustering.py --results-dir results/
"""

import json
import glob
import argparse
from pathlib import Path
from statistics import mean, stdev
from collections import defaultdict
import sys

sys.path.append(str(Path(__file__).parent.parent))


def analyze_clustering(results_dir: str):
    """Analyze all market results for clustering"""

    print("=" * 70)
    print("🔍 CLUSTERING DIAGNOSIS")
    print("=" * 70)

    # Load all results
    results_files = list(Path(results_dir).glob("market_*.json")) + \
                   list(Path(results_dir).glob("bayesian_*.json"))

    if not results_files:
        print(f"❌ No results found in {results_dir}")
        print(f"   Expected files matching: market_*.json or bayesian_*.json")
        return

    consensus_probs = []
    divergences = []
    products = []

    for result_file in results_files:
        with open(result_file) as f:
            data = json.load(f)

            # Handle different result formats
            if 'consensus_probability' in data:
                consensus_probs.append(data['consensus_probability'])
                divergences.append(data.get('divergence', 0))
                products.append(data.get('prompt', 'Unknown'))
            elif 'bayesian_prediction' in data:
                consensus_probs.append(data['bayesian_prediction']['adoption_probability'])
                divergences.append(data['bayesian_prediction'].get('uncertainty', 0))
                products.append(data.get('product', 'Unknown'))

    if not consensus_probs:
        print(f"❌ No valid results found")
        return

    # Calculate statistics
    print(f"\n📊 OVERALL STATISTICS ({len(consensus_probs)} simulations)")
    print("-" * 70)
    print(f"  Mean adoption:       {mean(consensus_probs)*100:.1f}%")
    print(f"  Std deviation:       {stdev(consensus_probs)*100:.1f}%")
    print(f"  Min:                 {min(consensus_probs)*100:.1f}%")
    print(f"  Max:                 {max(consensus_probs)*100:.1f}%")
    print(f"  Range:               {(max(consensus_probs) - min(consensus_probs))*100:.1f}%")
    print(f"  Mean divergence:     {mean(divergences)*100:.1f}%")

    # Diagnosis
    print(f"\n🚨 DIAGNOSIS")
    print("-" * 70)

    range_pct = (max(consensus_probs) - min(consensus_probs)) * 100
    mean_val = mean(consensus_probs) * 100

    issues = []

    if range_pct < 30:
        issues.append(f"❌ Range too narrow ({range_pct:.1f}%)")
        issues.append(f"   Expected: 30-60%, Got: {range_pct:.1f}%")
        issues.append(f"   Personas not discriminating between products!")

    if 45 < mean_val < 55:
        issues.append(f"❌ Mean clustering around 50% ({mean_val:.1f}%)")
        issues.append(f"   Suggests Delphi regression to mean")

    if stdev(consensus_probs) * 100 < 10:
        issues.append(f"❌ Low variance ({stdev(consensus_probs)*100:.1f}%)")
        issues.append(f"   All products scoring similarly")

    if issues:
        for issue in issues:
            print(f"  {issue}")
    else:
        print(f"  ✅ Distribution looks healthy!")

    # Show extreme cases
    print(f"\n📋 PRODUCT BREAKDOWN")
    print("-" * 70)

    sorted_results = sorted(zip(consensus_probs, products), key=lambda x: x[0])

    print(f"\n  LOWEST ADOPTION (Should be <30% for bad products):")
    for prob, product in sorted_results[:3]:
        print(f"    {prob*100:5.1f}% - {product[:60]}")

    print(f"\n  HIGHEST ADOPTION (Should be >70% for great products):")
    for prob, product in sorted_results[-3:]:
        print(f"    {prob*100:5.1f}% - {product[:60]}")

    # Price sensitivity test
    print(f"\n💰 PRICE SENSITIVITY TEST")
    print("-" * 70)

    price_tests = defaultdict(list)
    for prob, product in zip(consensus_probs, products):
        # Extract price from product description
        if '₹' in product:
            # Simple heuristic - might need adjustment
            for word in product.split():
                if '₹' in word:
                    price_tests[product.split('₹')[0].strip()].append((word, prob))

    for product_base, price_data in price_tests.items():
        if len(price_data) >= 2:
            print(f"\n  {product_base[:50]}:")
            sorted_prices = sorted(price_data, key=lambda x: x[0])
            for price, prob in sorted_prices:
                print(f"    {price}: {prob*100:.1f}% adoption")

            # Check if lower price has higher adoption
            if len(sorted_prices) >= 2:
                if sorted_prices[0][1] < sorted_prices[-1][1]:
                    print(f"    ⚠️  WARNING: Higher price has higher adoption!")

    return consensus_probs


def test_extreme_cases():
    """Suggest extreme test cases"""

    print(f"\n" + "=" * 70)
    print(f"🧪 RECOMMENDED TESTS")
    print("=" * 70)

    tests = [
        {
            "name": "Guaranteed Success",
            "product": "Free ₹100 Amazon gift card, no strings attached",
            "expected": ">80%",
            "command": """python3 scripts/market_runner_v3.py \\
    --product "Free ₹100 Amazon gift card, no strings attached" \\
    --count 50"""
        },
        {
            "name": "Guaranteed Failure",
            "product": "₹50,000 gold-plated toothbrush, door-to-door sales only",
            "expected": "<20%",
            "command": """python3 scripts/market_runner_v3.py \\
    --product "₹50,000 gold-plated toothbrush, door-to-door sales" \\
    --count 50"""
        },
        {
            "name": "Price Sensitivity",
            "product": "Same product at ₹99, ₹299, ₹999",
            "expected": "₹99 > ₹299 > ₹999",
            "command": """# Run 3 simulations
python3 scripts/market_runner_v3.py --product "Premium facewash, ₹99" --count 50
python3 scripts/market_runner_v3.py --product "Premium facewash, ₹299" --count 50
python3 scripts/market_runner_v3.py --product "Premium facewash, ₹999" --count 50"""
        }
    ]

    for test in tests:
        print(f"\n{test['name']}")
        print(f"  Product:  {test['product']}")
        print(f"  Expected: {test['expected']}")
        print(f"  Command:")
        for line in test['command'].split('\n'):
            print(f"    {line}")


def suggest_fixes():
    """Suggest fixes for clustering issue"""

    print(f"\n" + "=" * 70)
    print(f"🔧 SUGGESTED FIXES")
    print("=" * 70)

    fixes = [
        {
            "issue": "Personas not using DNA traits",
            "fix": "Add DNA trait influence to voting prompt",
            "code": """# In src/agentic/delphi.py or market simulator
prompt = f'''
You are a persona with these traits:
- Price sensitivity: {persona.dna.price_sensitivity} (0=insensitive, 1=very sensitive)
- Trust bias: {persona.dna.trust_bias} (0=skeptical, 1=trusting)
- Ad susceptibility: {persona.dna.ad_susceptibility}

IMPORTANT: Let these traits influence your decision!
If price_sensitivity is high (>0.7), reject expensive products.
If trust_bias is low (<0.3), be skeptical of claims.
'''"""
        },
        {
            "issue": "Delphi causing regression to mean",
            "fix": "Show distribution, not just mean",
            "code": """# Instead of showing mean in round 2+
previous_mean = 0.52  # BAD - causes regression

# Show full distribution
previous_votes = [0.2, 0.3, 0.7, 0.8]  # GOOD - personas see variance"""
        },
        {
            "issue": "LLM being risk-averse",
            "fix": "Add temperature and explicit instructions",
            "code": """# Use higher temperature for diversity
response = client.messages.create(
    model="claude-sonnet-4",
    temperature=0.8,  # Higher = more diverse (was probably 0.3)
    messages=[...]
)

# Add to prompt:
"Give your genuine opinion. Don't average or moderate your response.
Extreme views (0-20% or 80-100%) are okay if warranted!"
"""
        },
        {
            "issue": "Insufficient persona diversity",
            "fix": "Create extreme personas",
            "code": """# Add these persona types:
extreme_personas = [
    # Ultra budget
    {"income": 15000, "price_sensitivity": 0.95, "trust_bias": 0.2},

    # Ultra premium
    {"income": 500000, "price_sensitivity": 0.1, "trust_bias": 0.8},

    # Scam paranoid
    {"fear_of_scams": 0.95, "trust_bias": 0.1},

    # Early adopter
    {"ad_susceptibility": 0.9, "switching_likelihood": 0.9}
]"""
        }
    ]

    for i, fix in enumerate(fixes, 1):
        print(f"\n{i}. {fix['issue']}")
        print(f"   Fix: {fix['fix']}")
        print(f"   Code example:")
        for line in fix['code'].split('\n'):
            print(f"     {line}")


def main():
    parser = argparse.ArgumentParser(
        description="Diagnose 50% clustering in market simulations"
    )

    parser.add_argument(
        '--results-dir',
        type=str,
        default='results',
        help='Directory containing market results'
    )

    parser.add_argument(
        '--suggest-tests',
        action='store_true',
        help='Show recommended test cases'
    )

    parser.add_argument(
        '--suggest-fixes',
        action='store_true',
        help='Show suggested fixes'
    )

    args = parser.parse_args()

    # Run analysis
    analyze_clustering(args.results_dir)

    if args.suggest_tests:
        test_extreme_cases()

    if args.suggest_fixes:
        suggest_fixes()

    # Always show summary
    print(f"\n" + "=" * 70)
    print(f"📝 SUMMARY")
    print("=" * 70)
    print(f"""
If your results show:
  • Range < 30%: Personas not discriminating
  • Mean ≈ 50%: Delphi regression to mean
  • Std dev < 10%: Insufficient diversity

Next steps:
  1. Run diagnostic tests: --suggest-tests
  2. Implement fixes: --suggest-fixes
  3. Re-run simulations
  4. Verify range is now 30-60%

For detailed help:
  python3 scripts/diagnose_clustering.py --suggest-tests --suggest-fixes
""")


if __name__ == "__main__":
    main()
