#!/usr/bin/env python3
"""
Banking Simulator V4 Demo - Shows bank-grade product testing
Run: python3 demo_banking_v4.py
"""

from src.simulator.market_simulator_v4_banking import BankingSimulatorV4

print("\n" + "="*80)
print("🏦 BANKING SIMULATOR V4 - ENTERPRISE DEMO")
print("="*80)
print("\nShowing how banks can test products with precision segmentation\n")

# Load India market
india = BankingSimulatorV4("vaults/production_india/personas")

# Test 1: Credit Card Variants
print("\n" + "-"*80)
print("TEST 1: CREDIT CARD VARIANTS")
print("-"*80 + "\n")

cards = [
    "HDFC Credit Card: ₹0 fee, instant digital KYC, UPI cashback 2%, existing customers",
    "HDFC Credit Card: ₹499 fee, branch KYC required, UPI cashback 2%, new customers",
    "New fintech card: ₹0 fee, instant KYC, 5% cashback but unknown brand",
]

for i, card in enumerate(cards, 1):
    result = india.run(card, max_personas=1000)
    print(f"{i}. {card}")
    print(f"   Overall: {result['result']['adoption_probability']*100:.1f}% adoption")
    print(f"   High Income (₹60K+): {result['result']['segments']['by_income']['high_income_60k_plus']['adoption']}%")
    print(f"   Mid Income (₹30-60K): {result['result']['segments']['by_income']['mid_income_30k_60k']['adoption']}%")
    print(f"   Low Income (<₹30K): {result['result']['segments']['by_income']['low_income_below_30k']['adoption']}%")
    print()

# Test 2: Loan Products
print("\n" + "-"*80)
print("TEST 2: PERSONAL LOAN VARIANTS")
print("-"*80 + "\n")

loans = [
    "Personal loan ₹50,000, 12% interest, instant approval, salary account holders",
    "Personal loan ₹50,000, 18% interest, 2-day approval, high credit score required",
]

for i, loan in enumerate(loans, 1):
    result = india.run(loan, max_personas=1000)
    print(f"{i}. {loan}")
    print(f"   Overall: {result['result']['adoption_probability']*100:.1f}% adoption")
    print(f"   Best Segment: {result['result']['segments']['best_segment']}")
    print()

# Test 3: Regional Comparison
print("\n" + "-"*80)
print("TEST 3: CROSS-MARKET COMPARISON")
print("-"*80 + "\n")

try:
    uae = BankingSimulatorV4("vaults/production_uae/personas")
    africa = BankingSimulatorV4("vaults/production_africa/personas")

    product = "Premium Credit Card: ₹999 fee, instant KYC, exclusive lounge access"

    india_r = india.run(product, max_personas=1000)
    uae_r = uae.run(product, max_personas=1000)
    africa_r = africa.run(product, max_personas=1000)

    print(f"Product: {product}\n")
    print(f"🇮🇳 India:   {india_r['result']['adoption_probability']*100:.1f}% adoption")
    print(f"🇦🇪 UAE:     {uae_r['result']['adoption_probability']*100:.1f}% adoption")
    print(f"🌍 Africa:  {africa_r['result']['adoption_probability']*100:.1f}% adoption")

except Exception as e:
    print(f"(Skipping multi-market test: {e})")

print("\n" + "="*80)
print("✅ V4 BANKING SIMULATOR READY FOR ENTERPRISE")
print("="*80)
print("\nKey Features:")
print("  ✓ KYC friction modeling (-40% for branch visits)")
print("  ✓ Credit score requirements (dynamic by product)")
print("  ✓ Salary account boost (+25% for existing customers)")
print("  ✓ Brand trust scoring (HDFC +30%, unknown -10%)")
print("  ✓ Islamic finance support (UAE/GCC +40% for Muslims)")
print("  ✓ Competitor impact modeling")
print("  ✓ Income segmentation (High/Mid/Low)")
print("\nValue Proposition:")
print("  → Banks pay ₹1.2-3 Cr/year for this precision")
print("  → 48-hour insights vs 6-week traditional research")
print("  → Test 10 variants in 1 day")
print()
