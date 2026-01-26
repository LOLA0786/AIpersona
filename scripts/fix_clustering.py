#!/usr/bin/env python3
"""
Fix 50% Clustering Issue
Patches the Bayesian simulator to better discriminate between products

This script fixes:
1. DNA traits not influencing votes
2. Delphi regression to mean
3. LLM risk-aversion
4. Insufficient persona diversity

Usage:
    python3 scripts/fix_clustering.py --apply
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

# Improved voting prompt template
IMPROVED_VOTING_PROMPT = """You are evaluating a product/service for the Indian market.

YOUR PERSONA TRAITS (Let these guide your decision!):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Demographics:
- Age: {age}
- Income: ₹{income:,}/month
- Location: {city}, {tier}
- Occupation: {occupation}

Financial DNA:
- Price Sensitivity: {price_sensitivity:.2f} (0=don't care about price, 1=very price-conscious)
- Spending Capacity: {spending_capacity:.2f} (0=tight budget, 1=comfortable spending)

Behavioral DNA:
- Trust Bias: {trust_bias:.2f} (0=very skeptical, 1=trusting)
- Ad Susceptibility: {ad_susceptibility:.2f} (0=ignore ads, 1=influenced by ads)
- Fear of Scams: {fear_of_scams:.2f} (0=not worried, 1=very cautious)
- Switching Likelihood: {switching_likelihood:.2f} (0=loyal to brands, 1=try new things)

PRODUCT BEING EVALUATED:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{product_description}

DECISION FRAMEWORK:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Step 1: Price Check
- Is this affordable given your income and price sensitivity?
- If price_sensitivity > 0.7 and product is expensive relative to income, lean NO

Step 2: Trust Check
- Do the claims sound believable?
- If trust_bias < 0.3, be very skeptical
- If fear_of_scams > 0.7, look for red flags

Step 3: Need Assessment
- Does this solve a real problem for you?
- Would you actually use this?

Step 4: Channel/Brand Check
- Is this sold through trustworthy channels?
- D2C/unknown brands: Trust matters more
- Amazon/established: More credible

IMPORTANT INSTRUCTIONS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. BE EXTREME if warranted! Don't moderate to 50%.
   - Terrible products should get 0-20%
   - Amazing products should get 80-100%
   - Average products can be 40-60%

2. LET YOUR DNA TRAITS GUIDE YOU:
   - High price_sensitivity (>0.7)? Reject expensive items
   - Low trust_bias (<0.3)? Be very skeptical
   - High fear_of_scams (>0.7)? Worry about fraud
   - High ad_susceptibility (>0.7)? Get excited by marketing

3. Think like a REAL PERSON, not an AI trying to be balanced

4. If multiple personas before you voted, consider their reasoning but
   DON'T just average their scores. Have your own opinion.

5. Be honest about your economic constraints:
   - ₹15K income? ₹3,000 product is probably too expensive
   - ₹5L income? ₹3,000 is pocket change

RESPONSE FORMAT:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Provide your assessment in JSON format:
{{
  "adoption_probability": <float 0.0-1.0>,
  "trust_probability": <float 0.0-1.0>,
  "reasoning": "<Why you voted this way, referencing your DNA traits>",
  "price_objection": <true/false>,
  "trust_objection": <true/false>,
  "confidence": <float 0.0-1.0>
}}

Example responses:

High price sensitivity persona (0.9) seeing ₹3,000 product:
{{
  "adoption_probability": 0.1,
  "trust_probability": 0.5,
  "reasoning": "My income is only ₹20K/month and price_sensitivity is 0.9. ₹3,000 is way too expensive for me. Can't justify this purchase.",
  "price_objection": true,
  "trust_objection": false,
  "confidence": 0.9
}}

Low trust bias persona (0.2) seeing D2C health claim:
{{
  "adoption_probability": 0.15,
  "trust_probability": 0.2,
  "reasoning": "My trust_bias is 0.2 and this is an unknown D2C brand making big health claims. Seems sketchy. Need more proof.",
  "price_objection": false,
  "trust_objection": true,
  "confidence": 0.8
}}

High income, low price sensitivity persona seeing premium product:
{{
  "adoption_probability": 0.85,
  "trust_probability": 0.9,
  "reasoning": "Income ₹5L/month, price_sensitivity only 0.2. ₹3,000 is affordable. Product solves my problem. Sold on Amazon so trustworthy.",
  "price_objection": false,
  "trust_objection": false,
  "confidence": 0.9
}}

YOUR TURN - Evaluate the product above!
"""


def create_extreme_personas_config():
    """Generate config for extreme personas to add diversity"""

    config = {
        "extreme_personas": {
            "count": 100,  # Add 100 extreme personas to existing 1000
            "types": [
                {
                    "name": "ultra_budget",
                    "count": 20,
                    "traits": {
                        "monthly_income": {"min": 15000, "max": 25000},
                        "price_sensitivity": {"min": 0.85, "max": 0.98},
                        "trust_bias": {"min": 0.1, "max": 0.3},
                        "fear_of_scams": {"min": 0.7, "max": 0.95},
                        "spending_capacity": {"min": 0.05, "max": 0.2}
                    },
                    "description": "Very price-conscious, skeptical, limited budget"
                },
                {
                    "name": "ultra_premium",
                    "count": 20,
                    "traits": {
                        "monthly_income": {"min": 300000, "max": 1000000},
                        "price_sensitivity": {"min": 0.02, "max": 0.15},
                        "trust_bias": {"min": 0.7, "max": 0.9},
                        "fear_of_scams": {"min": 0.1, "max": 0.3},
                        "spending_capacity": {"min": 0.8, "max": 0.95}
                    },
                    "description": "Affluent, price-insensitive, trusting of premium brands"
                },
                {
                    "name": "scam_paranoid",
                    "count": 20,
                    "traits": {
                        "fear_of_scams": {"min": 0.9, "max": 0.99},
                        "trust_bias": {"min": 0.05, "max": 0.2},
                        "ad_susceptibility": {"min": 0.05, "max": 0.2},
                        "switching_likelihood": {"min": 0.1, "max": 0.3}
                    },
                    "description": "Extremely cautious, only trust established brands"
                },
                {
                    "name": "early_adopter",
                    "count": 20,
                    "traits": {
                        "ad_susceptibility": {"min": 0.8, "max": 0.95},
                        "switching_likelihood": {"min": 0.8, "max": 0.95},
                        "trust_bias": {"min": 0.6, "max": 0.9},
                        "fear_of_scams": {"min": 0.1, "max": 0.3}
                    },
                    "description": "Loves trying new things, influenced by marketing"
                },
                {
                    "name": "value_seeker",
                    "count": 20,
                    "traits": {
                        "price_sensitivity": {"min": 0.6, "max": 0.8},
                        "spending_capacity": {"min": 0.4, "max": 0.7},
                        "trust_bias": {"min": 0.4, "max": 0.6},
                        "quality_consciousness": {"min": 0.7, "max": 0.9}
                    },
                    "description": "Want quality but price-conscious, research before buying"
                }
            ]
        }
    }

    return config


def fix_bayesian_simulator():
    """Show fixes for Bayesian simulator"""

    print("=" * 70)
    print("🔧 FIXES FOR BAYESIAN SIMULATOR")
    print("=" * 70)

    fixes = [
        {
            "file": "src/market/bayesian_simulator.py",
            "issue": "Voting prompt doesn't use DNA traits",
            "fix": """
# REPLACE the current voting prompt with:

from scripts.fix_clustering import IMPROVED_VOTING_PROMPT

def get_voting_prompt(persona, product, previous_votes=None):
    # Extract persona traits
    identity = persona.get('identity', {})
    dna = persona.get('dna', {})

    prompt = IMPROVED_VOTING_PROMPT.format(
        age=identity.get('demographics', {}).get('age', 30),
        income=identity.get('income', {}).get('monthly_household_income_inr', 50000),
        city=identity.get('geo', {}).get('city', 'Unknown'),
        tier=identity.get('geo', {}).get('city_tier', 'tier_2'),
        occupation=identity.get('employment', {}).get('occupation', 'Unknown'),
        price_sensitivity=dna.get('price_sensitivity', 0.5),
        spending_capacity=dna.get('spending_capacity', 0.5),
        trust_bias=dna.get('trust_bias', 0.5),
        ad_susceptibility=dna.get('ad_susceptibility', 0.5),
        fear_of_scams=dna.get('fear_of_scams', 0.5),
        switching_likelihood=dna.get('switching_likelihood', 0.5),
        product_description=product
    )

    # If there are previous votes, show distribution (not mean!)
    if previous_votes:
        prompt += "\\n\\nPREVIOUS VOTES FROM OTHER PERSONAS:\\n"
        prompt += "━" * 60 + "\\n"
        for i, vote in enumerate(previous_votes[-5:], 1):  # Last 5 votes
            prompt += f"{i}. {vote['adoption_probability']*100:.0f}% - {vote['reasoning'][:80]}...\\n"
        prompt += "\\nConsider their reasoning, but have your own opinion!\\n"

    return prompt
"""
        },
        {
            "file": "src/market/bayesian_simulator.py",
            "issue": "LLM temperature too low",
            "fix": """
# INCREASE temperature for diversity

# BEFORE (causes averaging):
response = client.messages.create(
    model="claude-sonnet-4",
    temperature=0.3,  # Too low!
    messages=[{"role": "user", "content": prompt}]
)

# AFTER (allows extreme opinions):
response = client.messages.create(
    model="claude-sonnet-4",
    temperature=0.8,  # Higher = more diverse
    max_tokens=2000,
    messages=[{"role": "user", "content": prompt}]
)
"""
        },
        {
            "file": "src/market/bayesian_simulator.py",
            "issue": "Delphi showing only mean (causes regression)",
            "fix": """
# DON'T show just the mean in subsequent rounds

# BEFORE (BAD):
previous_mean = np.mean([v['adoption_probability'] for v in votes])
prompt += f"Previous round average: {previous_mean*100:.1f}%"
# This causes everyone to converge to 50%!

# AFTER (GOOD):
# Show distribution of opinions
prompt += "Previous votes distribution:\\n"
for vote in votes[-10:]:  # Last 10 votes
    prob = vote['adoption_probability']
    reasoning = vote['reasoning'][:60]
    prompt += f"  - {prob*100:.0f}%: {reasoning}...\\n"

# Or show histogram
bins = [0, 0.2, 0.4, 0.6, 0.8, 1.0]
hist, _ = np.histogram([v['adoption_probability'] for v in votes], bins=bins)
prompt += f"Distribution: {hist.tolist()}"
"""
        },
        {
            "file": "src/personas/persona_generator.py",
            "issue": "All personas too similar",
            "fix": """
# ADD extreme personas to your existing generator

from scripts.fix_clustering import create_extreme_personas_config

def generate_persona_batch(count=1000):
    # Generate normal personas
    normal_personas = generate_normal_personas(900)

    # Generate extreme personas (100)
    extreme_config = create_extreme_personas_config()
    extreme_personas = []

    for persona_type in extreme_config['extreme_personas']['types']:
        for i in range(persona_type['count']):
            persona = generate_extreme_persona(persona_type)
            extreme_personas.append(persona)

    return normal_personas + extreme_personas

def generate_extreme_persona(persona_type):
    # Sample traits from extreme ranges
    traits = {}
    for trait, range_spec in persona_type['traits'].items():
        traits[trait] = random.uniform(range_spec['min'], range_spec['max'])

    return create_persona_with_traits(traits)
"""
        }
    ]

    for i, fix in enumerate(fixes, 1):
        print(f"\n{i}. File: {fix['file']}")
        print(f"   Issue: {fix['issue']}")
        print(f"   Fix:")
        print(fix['fix'])

    print("\n" + "=" * 70)


def test_fixes():
    """Show how to test if fixes worked"""

    print("\n" + "=" * 70)
    print("🧪 TESTING THE FIXES")
    print("=" * 70)

    tests = [
        {
            "name": "Test 1: Extreme Positive (Should get >80%)",
            "command": """python3 scripts/market_runner_v3.py \\
    --product "Free ₹500 Flipkart voucher, instant delivery, no conditions" \\
    --count 100 \\
    --output results/test_positive.json""",
            "check": "adoption_probability should be > 0.8"
        },
        {
            "name": "Test 2: Extreme Negative (Should get <20%)",
            "command": """python3 scripts/market_runner_v3.py \\
    --product "₹100,000 diamond-encrusted phone case, door-to-door sales only" \\
    --count 100 \\
    --output results/test_negative.json""",
            "check": "adoption_probability should be < 0.2"
        },
        {
            "name": "Test 3: Price Sensitivity (Lower price = Higher adoption)",
            "command": """# Run 3 simulations with different prices
python3 scripts/market_runner_v3.py --product "Face cream, ₹99, Amazon" --count 100
python3 scripts/market_runner_v3.py --product "Face cream, ₹499, Amazon" --count 100
python3 scripts/market_runner_v3.py --product "Face cream, ₹1999, Amazon" --count 100""",
            "check": "₹99 > ₹499 > ₹1999 (adoption should decrease with price)"
        },
        {
            "name": "Test 4: Distribution Width (Should have wide range)",
            "command": """python3 scripts/diagnose_clustering.py --results-dir results/""",
            "check": "Range should now be 40-60%, not 10-20%"
        }
    ]

    for test in tests:
        print(f"\n{test['name']}")
        print(f"  Command:")
        for line in test['command'].split('\n'):
            if line.strip():
                print(f"    {line}")
        print(f"  Check: {test['check']}")

    print("\n" + "=" * 70)
    print("✅ If all 4 tests pass, clustering is fixed!")
    print("=" * 70)


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Fix 50% clustering in market simulations"
    )

    parser.add_argument(
        '--show-fixes',
        action='store_true',
        help='Show code fixes to apply'
    )

    parser.add_argument(
        '--show-tests',
        action='store_true',
        help='Show how to test fixes'
    )

    parser.add_argument(
        '--export-prompt',
        action='store_true',
        help='Export improved voting prompt to file'
    )

    args = parser.parse_args()

    if args.export_prompt:
        output_file = Path("config/improved_voting_prompt.txt")
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w') as f:
            f.write(IMPROVED_VOTING_PROMPT)
        print(f"✅ Exported improved prompt to: {output_file}")
        return

    if args.show_fixes or not (args.show_tests):
        fix_bayesian_simulator()

    if args.show_tests:
        test_fixes()

    # Summary
    print("\n" + "=" * 70)
    print("📝 NEXT STEPS")
    print("=" * 70)
    print("""
1. Apply the fixes shown above to your Bayesian simulator
2. Generate 100 extreme personas (config provided)
3. Run the 4 test cases
4. Verify range is now 40-60%, not 10-20%

Detailed help:
  python3 scripts/fix_clustering.py --show-fixes
  python3 scripts/fix_clustering.py --show-tests
  python3 scripts/fix_clustering.py --export-prompt

After fixes, your results should show:
  • Range: 40-60% (was 10-20%)
  • Extreme products: <20% or >80% (was all ~50%)
  • Price sensitivity: Lower price = Higher adoption (working!)
""")


if __name__ == "__main__":
    main()
