#!/bin/bash
# Client Demo Script
# Run this in front of a client to show AIpersona in action

set -e
export PYTHONPATH=/Users/rinky/AIpersona

echo "🎯 AIpersona Live Demo"
echo "====================="
echo ""

# Step 1: Show existing personas
echo "📊 Step 1: Indian Personas Generated"
echo "====================================="
echo ""

PERSONA_COUNT=$(ls vaults/client_demo/personas/ 2>/dev/null | wc -l | tr -d ' ')
if [ "$PERSONA_COUNT" -lt "5" ]; then
  echo "Generating 30 demo personas..."
  python3 scripts/gen_sample_personas.py
  PERSONA_COUNT=30
fi

echo "✓ We have $PERSONA_COUNT authentic Indian personas"
echo ""
echo "👤 Sample Persona (Mumbai, Age 32, Tech professional):"
cat vaults/client_demo/personas/IN-PER-000001.json | python3 -c "
import json, sys
p = json.load(sys.stdin)
print(f\"  Name: {p['identity']['name']['full_name']}\")
print(f\"  Age: {p['identity']['demographics']['age']}\")
print(f\"  City: {p['identity']['geo']['city']} (Tier {p['identity']['geo']['city_tier'][-1]})\")
print(f\"  Income: ₹{p['identity']['income']['monthly_household_income_inr']:,}/month\")
print(f\"  Trust Bias: {p['dna']['trust_bias']:.2f} (0=skeptical, 1=trusting)\")
print(f\"  Price Sensitivity: {p['dna']['price_sensitivity']:.2f}\")
print(f\"  Voice: {p['voice']['sample_phrases'][0]}\")
"
echo ""
sleep 2

# Step 2: Ask for product
echo "🎲 Step 2: Run Prediction Market"
echo "================================="
echo ""
echo "Let's test a product idea:"
echo "  Product: UPI Credit Line - Pay later, 0% interest for 30 days"
echo ""
echo "Running prediction market with $PERSONA_COUNT personas (5 rounds)..."
sleep 1

# Run market
python3 scripts/market_runner_v2.py \
  --product "UPI credit line: Pay later, 0% interest for 30 days" \
  --vault-id client_demo \
  --rounds 5 > /tmp/market_output.txt 2>&1

echo "✓ Market simulation complete!"
echo ""
sleep 1

# Step 3: Show results
echo "📈 Step 3: Prediction Results"
echo "============================="
echo ""

MARKET_FILE=$(ls -t results/market_*.json | head -1)
cat $MARKET_FILE | python3 -c "
import json, sys
r = json.load(sys.stdin)
fp = r['final_prediction']

print('ADOPTION PREDICTION:')
print(f\"  Adoption Probability: {fp['adoption_probability']:.0%}\")
print(f\"  Trust Probability: {fp['trust_probability']:.0%}\")
print(f\"  Confidence Level: {fp['confidence_level'].upper()}\")
print(f\"  Divergence: {fp.get('divergence', 0):.0%} (lower = more consensus)\")
print('')
print('RECOMMENDATION:')
if 'recommendation' in r:
    print(f\"  {r['recommendation']}\")
else:
    if fp['adoption_probability'] > 0.7:
        print('  ✅ Strong adoption signal! Proceed to limited beta.')
    elif fp['adoption_probability'] > 0.5:
        print('  ⚠️  Moderate adoption. Test with small segment first.')
    else:
        print('  ❌ Low adoption predicted. Revisit product features.')
print('')
print('KEY INSIGHTS:')
if 'key_insights' in r:
    for insight in r['key_insights'][:3]:
        print(f\"  • {insight}\")
else:
    print(f\"  • {r.get('personas_analyzed', 30)} personas analyzed across Tier 1/2/3 cities\")
    print(f\"  • Trust probability indicates {'strong' if fp['trust_probability'] > 0.7 else 'moderate'} brand trust\")
    print(f\"  • Confidence level is {fp['confidence_level']}\")
"
echo ""

# Step 4: Show what's included
echo "💼 What You Get:"
echo "================"
echo "  ✓ 500-1000 personas (₹5L tier)"
echo "  ✓ 5-7 round prediction market"
echo "  ✓ Adoption & trust probability"
echo "  ✓ Key insights by segment"
echo "  ✓ Full JSON report (see: $MARKET_FILE)"
echo "  ✓ 48-hour delivery"
echo ""

# Step 5: Pricing
echo "💰 Pricing Options:"
echo "==================="
echo "  Tier 1: ₹5L (Base market, no encryption)"
echo "  Tier 2: ₹15L (+ Encryption + Audit trails for banks)"
echo "  Tier 3: ₹25L (+ Governance + Policy enforcement)"
echo "  Tier 4: ₹25L-1Cr (+ Cost optimization + Advanced analytics)"
echo ""

echo "=============================="
echo "✅ DEMO COMPLETE!"
echo "=============================="
echo ""
echo "Full report available at: $MARKET_FILE"
echo ""
echo "Questions? Read MONETIZATION.md for pricing details."
