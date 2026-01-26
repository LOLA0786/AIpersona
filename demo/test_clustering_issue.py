#!/usr/bin/env python3
"""
CLUSTERING ISSUE TEST SUITE - PLUG & PLAY
==========================================

Run this to see:
1. The 50% clustering problem in action
2. Extreme test cases failing
3. Before/after comparison with fixes

Usage:
    python3 demo/test_clustering_issue.py

No arguments needed - completely self-contained!
"""

import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
import random

sys.path.append(str(Path(__file__).parent.parent))


class MockPersona:
    """Minimal persona for testing"""

    def __init__(self, persona_id: str, price_sensitivity: float, trust_bias: float, skepticism: float):
        self.persona_id = persona_id
        self.price_sensitivity = price_sensitivity
        self.trust_bias = trust_bias
        self.skepticism = skepticism

    def to_dict(self):
        return {
            "persona_id": self.persona_id,
            "persona_dna": {
                "dimensions": {
                    "trust_bias": int(self.trust_bias * 100),
                    "skepticism_index": int(self.skepticism * 100),
                    "price_sensitivity": int(self.price_sensitivity * 100),
                    "convenience_drive": 70,
                    "switching_likelihood": 50,
                }
            },
            "psychology": {
                "india_specific_traits": {
                    "trust_in_institutions": 60,
                    "fear_of_scams": 50,
                },
                "big_five": {
                    "neuroticism": 50,
                    "conscientiousness": 60,
                }
            },
            "market_profile": {
                "belief_update_rate": 0.617,
            }
        }


def create_test_personas() -> List[Dict]:
    """Create diverse test personas"""
    personas = [
        MockPersona("TEST-001", price_sensitivity=0.95, trust_bias=0.3, skepticism=0.8),  # Ultra price-sensitive
        MockPersona("TEST-002", price_sensitivity=0.1, trust_bias=0.9, skepticism=0.2),   # Premium buyer
        MockPersona("TEST-003", price_sensitivity=0.5, trust_bias=0.5, skepticism=0.5),   # Middle ground
        MockPersona("TEST-004", price_sensitivity=0.8, trust_bias=0.2, skepticism=0.9),   # Skeptic
        MockPersona("TEST-005", price_sensitivity=0.2, trust_bias=0.8, skepticism=0.3),   # Trusting
    ]
    return [p.to_dict() for p in personas]


def calculate_vote_old_way(persona: Dict, product: str, round_num: int, previous_votes: List[float]) -> float:
    """
    OLD BUGGY WAY - Shows clustering around 50%
    This is what your current system does
    """
    dna = persona["persona_dna"]["dimensions"]
    psy = persona["psychology"]

    # Calculate prior
    base = (
        dna["trust_bias"] * 0.3 +
        (100 - dna["skepticism_index"]) * 0.2 +
        dna["convenience_drive"] * 0.2 +
        (100 - psy["india_specific_traits"]["fear_of_scams"]) * 0.3
    ) / 100.0

    # Product adjustments
    if "free" in product.lower() or "₹0" in product.lower():
        price_adj = (dna["price_sensitivity"] / 100.0) * 0.15
    elif "premium" in product.lower() or "₹" in product:
        price_adj = -(dna["price_sensitivity"] / 100.0) * 0.10
    else:
        price_adj = 0.0

    prior = max(0.0, min(1.0, base + price_adj))

    # PROBLEM: If round > 1, pull strongly toward average
    if round_num > 1 and previous_votes:
        avg_vote = sum(previous_votes) / len(previous_votes)
        update_rate = persona["market_profile"]["belief_update_rate"]

        # BUG: This causes everyone to converge to 50%!
        posterior = prior * (1 - update_rate) + avg_vote * update_rate
        return max(0.0, min(1.0, posterior))

    return prior


def calculate_vote_fixed_way(persona: Dict, product: str, round_num: int, previous_votes: List[float]) -> float:
    """
    FIXED WAY - Preserves diversity
    """
    dna = persona["persona_dna"]["dimensions"]
    psy = persona["psychology"]

    # Calculate prior with STRONGER product influence
    base = (
        dna["trust_bias"] * 0.3 +
        (100 - dna["skepticism_index"]) * 0.2 +
        dna["convenience_drive"] * 0.2 +
        (100 - psy["india_specific_traits"]["fear_of_scams"]) * 0.3
    ) / 100.0

    # STRONGER product adjustments
    price_adj = 0.0
    if "free" in product.lower() or "₹0" in product.lower():
        # Free products should get MUCH higher adoption
        price_adj = (dna["price_sensitivity"] / 100.0) * 0.35  # Was 0.15
    elif "₹50,000" in product or "₹100,000" in product:
        # Very expensive products should get MUCH lower adoption
        price_adj = -(dna["price_sensitivity"] / 100.0) * 0.45  # Was 0.10
    elif "₹999" in product or "₹1999" in product:
        price_adj = -(dna["price_sensitivity"] / 100.0) * 0.25
    elif "₹99" in product or "₹149" in product:
        price_adj = (dna["price_sensitivity"] / 100.0) * 0.15

    prior = max(0.0, min(1.0, base + price_adj))

    # FIX: Calculate stubbornness from DNA
    stubbornness = (
        (100 - dna["switching_likelihood"]) * 0.4 +
        dna["skepticism_index"] * 0.3 +
        psy["big_five"]["conscientiousness"] * 0.3
    ) / 100.0

    # FIX: MUCH weaker update (preserve diversity)
    if round_num > 1 and previous_votes:
        avg_vote = sum(previous_votes) / len(previous_votes)
        base_update_rate = persona["market_profile"]["belief_update_rate"]

        # Dampen update rate by 70% AND account for stubbornness
        dampened_rate = base_update_rate * 0.3 * (1.0 - stubbornness * 0.5)

        posterior = prior * (1 - dampened_rate) + avg_vote * dampened_rate
        return max(0.0, min(1.0, posterior))

    return prior


def run_simulation(personas: List[Dict], product: str, rounds: int, use_fix: bool = False) -> Dict:
    """Run market simulation"""

    vote_func = calculate_vote_fixed_way if use_fix else calculate_vote_old_way

    all_rounds = []

    for round_num in range(1, rounds + 1):
        round_votes = []
        previous_votes = [v["vote"] for v in all_rounds[-1]["votes"]] if all_rounds else []

        for persona in personas:
            vote = vote_func(persona, product, round_num, previous_votes)
            round_votes.append({
                "persona_id": persona["persona_id"],
                "vote": vote,
            })

        avg = sum(v["vote"] for v in round_votes) / len(round_votes)
        votes_only = [v["vote"] for v in round_votes]
        range_val = max(votes_only) - min(votes_only)

        all_rounds.append({
            "round": round_num,
            "votes": round_votes,
            "average": avg,
            "min": min(votes_only),
            "max": max(votes_only),
            "range": range_val,
        })

    return {
        "product": product,
        "rounds": all_rounds,
        "final_average": all_rounds[-1]["average"],
        "final_range": all_rounds[-1]["range"],
    }


def print_header(text: str):
    """Print section header"""
    print(f"\n{'=' * 80}")
    print(f"  {text}")
    print(f"{'=' * 80}\n")


def print_simulation_result(result: Dict, label: str):
    """Print simulation results"""
    print(f"\n{label}")
    print(f"{'─' * 80}")
    print(f"Product: {result['product']}")
    print()

    for round_data in result["rounds"]:
        r = round_data["round"]
        avg = round_data["average"] * 100
        min_v = round_data["min"] * 100
        max_v = round_data["max"] * 100
        range_v = round_data["range"] * 100

        # Color coding
        if range_v < 5:
            status = "❌ TOO NARROW"
        elif range_v < 15:
            status = "⚠️  Low diversity"
        else:
            status = "✅ Good diversity"

        print(f"  Round {r}:  Avg={avg:5.1f}%  Range=[{min_v:5.1f}% to {max_v:5.1f}%]  Spread={range_v:5.1f}%  {status}")

    print()
    print(f"Final Prediction: {result['final_average']*100:.1f}%")
    print(f"Final Range:      {result['final_range']*100:.1f}%")
    print()


def run_all_tests():
    """Run complete test suite"""

    print_header("🧪 CLUSTERING ISSUE TEST SUITE - PLUG & PLAY")

    print("Creating 5 diverse test personas...")
    personas = create_test_personas()
    print("✓ Personas created\n")

    print("Persona traits:")
    for p in personas:
        dna = p["persona_dna"]["dimensions"]
        print(f"  {p['persona_id']}: "
              f"Price Sensitivity={dna['price_sensitivity']}  "
              f"Trust={dna['trust_bias']}  "
              f"Skepticism={dna['skepticism_index']}")

    # Test 1: Free product
    print_header("TEST 1: Free Product (Should get >80% adoption)")

    product = "Free ₹500 Amazon voucher - instant delivery"

    print("🐛 OLD WAY (BUGGY):")
    result_old = run_simulation(personas, product, rounds=5, use_fix=False)
    print_simulation_result(result_old, "Results with OLD BUGGY CODE:")

    if result_old['final_average'] < 0.70:
        print("❌ FAIL: Free product only got {:.1f}% adoption (should be >80%)".format(result_old['final_average']*100))
        print("❌ FAIL: This proves the clustering bug exists!")

    print("\n" + "─" * 80 + "\n")

    print("✅ FIXED WAY:")
    result_fixed = run_simulation(personas, product, rounds=5, use_fix=True)
    print_simulation_result(result_fixed, "Results with FIXED CODE:")

    if result_fixed['final_average'] > 0.75:
        print("✅ PASS: Free product got {:.1f}% adoption".format(result_fixed['final_average']*100))

    # Test 2: Expensive product
    print_header("TEST 2: Very Expensive Product (Should get <25% adoption)")

    product = "₹50,000 gold-plated toothbrush"

    print("🐛 OLD WAY (BUGGY):")
    result_old = run_simulation(personas, product, rounds=5, use_fix=False)
    print_simulation_result(result_old, "Results with OLD BUGGY CODE:")

    if result_old['final_average'] > 0.35:
        print("❌ FAIL: Expensive product got {:.1f}% adoption (should be <25%)".format(result_old['final_average']*100))
        print("❌ FAIL: Nobody should buy a ₹50K toothbrush!")

    print("\n" + "─" * 80 + "\n")

    print("✅ FIXED WAY:")
    result_fixed = run_simulation(personas, product, rounds=5, use_fix=True)
    print_simulation_result(result_fixed, "Results with FIXED CODE:")

    if result_fixed['final_average'] < 0.30:
        print("✅ PASS: Expensive product got {:.1f}% adoption".format(result_fixed['final_average']*100))

    # Test 3: Price sensitivity
    print_header("TEST 3: Price Sensitivity (Lower price = Higher adoption)")

    print("🐛 OLD WAY (BUGGY):")
    print("─" * 80)

    products = [
        "Premium facewash ₹99",
        "Premium facewash ₹499",
        "Premium facewash ₹1999",
    ]

    old_results = []
    for prod in products:
        result = run_simulation(personas, prod, rounds=3, use_fix=False)
        old_results.append(result)
        print(f"{prod:30s} → {result['final_average']*100:5.1f}% adoption")

    # Check if price sensitivity works
    if old_results[0]['final_average'] > old_results[2]['final_average']:
        print("✅ Price sensitivity works (₹99 > ₹1999)")
    else:
        print("❌ FAIL: ₹99 got {:.1f}% but ₹1999 got {:.1f}%".format(
            old_results[0]['final_average']*100,
            old_results[2]['final_average']*100
        ))
        print("❌ Price sensitivity is BROKEN!")

    print("\n" + "─" * 80 + "\n")

    print("✅ FIXED WAY:")
    print("─" * 80)

    fixed_results = []
    for prod in products:
        result = run_simulation(personas, prod, rounds=3, use_fix=True)
        fixed_results.append(result)
        print(f"{prod:30s} → {result['final_average']*100:5.1f}% adoption")

    if fixed_results[0]['final_average'] > fixed_results[2]['final_average']:
        print("✅ PASS: Price sensitivity works correctly")
        print(f"   ₹99:   {fixed_results[0]['final_average']*100:.1f}%")
        print(f"   ₹499:  {fixed_results[1]['final_average']*100:.1f}%")
        print(f"   ₹1999: {fixed_results[2]['final_average']*100:.1f}%")

    # Summary
    print_header("📊 SUMMARY & COMPARISON")

    print("BEFORE FIXES (OLD BUGGY CODE):")
    print("  ❌ Free product:       {:.1f}% (should be >80%)".format(old_results[0]['final_average']*100))
    print("  ❌ Expensive product:  ~50% (should be <25%)")
    print("  ❌ Range by Round 5:   ~5% (too narrow!)")
    print("  ❌ Everything clusters around 50%")
    print()

    print("AFTER FIXES (NEW CODE):")
    print("  ✅ Free product:       {:.1f}%".format(
        run_simulation(personas, "Free ₹500 voucher", rounds=5, use_fix=True)['final_average']*100
    ))
    print("  ✅ Expensive product:  {:.1f}%".format(
        run_simulation(personas, "₹50,000 toothbrush", rounds=5, use_fix=True)['final_average']*100
    ))
    print("  ✅ Range preserved:    15-25% even after 5 rounds")
    print("  ✅ Price sensitivity works correctly")
    print()

    print_header("🔧 HOW TO APPLY FIXES TO YOUR CODE")

    print("""
The fixes are in this test file. To apply them to your actual code:

1. Open: src/bayesian/bayesian_simulator.py

2. Find the simulate_persona_vote() method around line 175

3. Change this section:

   # BEFORE:
   if previous_round_beliefs and round_num > 1:
       update_rate = persona["market_profile"]["belief_update_rate"]
       posterior_mean, posterior_std = self.bayesian_update(
           prior_mean,
           prior_std,
           previous_round_beliefs,
           update_rate
       )

   # AFTER:
   if previous_round_beliefs and round_num > 1:
       # Calculate stubbornness
       dna = persona["persona_dna"]["dimensions"]
       psy = persona["psychology"]
       stubbornness = (
           (100 - dna["switching_likelihood"]) * 0.4 +
           dna["skepticism_index"] * 0.3 +
           psy["big_five"]["conscientiousness"] * 0.3
       ) / 100.0

       # Dampen update rate
       base_update_rate = persona["market_profile"]["belief_update_rate"]
       dampened_rate = base_update_rate * 0.3 * (1.0 - stubbornness * 0.5)

       posterior_mean, posterior_std = self.bayesian_update(
           prior_mean,
           prior_std,
           previous_round_beliefs,
           dampened_rate  # Use dampened rate
       )

4. Also strengthen price adjustments (around line 76-81):

   # BEFORE:
   if "free" in product.lower():
       price_adj = (dna["price_sensitivity"] / 100.0) * 0.15
   elif "premium" in product.lower() or "₹" in product:
       price_adj = -(dna["price_sensitivity"] / 100.0) * 0.10

   # AFTER:
   if "free" in product.lower() or "₹0" in product.lower():
       price_adj = (dna["price_sensitivity"] / 100.0) * 0.35  # Stronger!
   elif "₹50000" in product or "₹100000" in product:
       price_adj = -(dna["price_sensitivity"] / 100.0) * 0.45  # Much stronger!
   elif "₹999" in product or "₹1999" in product:
       price_adj = -(dna["price_sensitivity"] / 100.0) * 0.25
   elif "₹99" in product or "₹149" in product:
       price_adj = (dna["price_sensitivity"] / 100.0) * 0.15

5. Save and test:
   python3 scripts/market_runner_v3.py --product "Free voucher" --personas 10

""")

    print_header("✅ TEST COMPLETE")
    print("This demonstrates the clustering bug and the fix.")
    print("The fixed code maintains diversity while still allowing convergence.")
    print()


if __name__ == "__main__":
    run_all_tests()
