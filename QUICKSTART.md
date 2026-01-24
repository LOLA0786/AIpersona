# ⚡ AIpersona Quick Start Guide

**Get your first prediction in 5 minutes. Start monetizing tomorrow.**

---

## 🎯 30-Second Overview

AIpersona generates fake Indian personas and predicts product adoption via AI simulation.

**Input:** Your product idea
**Output:** Adoption probability + trust score + full report

---

## 🚀 Installation (2 minutes)

```bash
# Clone repo
git clone https://github.com/LOLA0786/AIpersona.git
cd AIpersona

# Install dependencies
pip install -r requirements.txt

# (Optional) Add API keys for Tier 4 optimization
export ANTHROPIC_API_KEY="sk-ant-..."
export OPENAI_API_KEY="sk-..."
```

Done! No database, no cloud setup needed.

---

## 💡 Your First Prediction (3 minutes)

### Step 1: Generate Personas (30 seconds)
```bash
python scripts/persona_generator_v2.py \
  --count 50 \
  --vault-id demo

# Output: Generated 50 personas in vaults/demo/personas/
```

### Step 2: Run Market (2 minutes)
```bash
python scripts/market_runner_v2.py \
  --product "UPI credit line: 0% interest for 30 days" \
  --rounds 3 \
  --vault-id demo

# Output: Market result saved to results/market_20260124_*.json
```

### Step 3: View Results (30 seconds)
```bash
cat results/market_*.json | jq '.final_prediction'
```

**Sample Output:**
```json
{
  "adoption_probability": 0.67,
  "trust_probability": 0.72,
  "confidence_level": "high",
  "recommendation": "Strong signal. Proceed to beta."
}
```

✅ **DONE!** You just predicted adoption for a fintech product.

---

## 🎓 Demo by Pricing Tier

### Tier 1: Base Market (₹5L) - 2 minutes
```bash
# Generate + Run + Export
python scripts/persona_generator_v2.py --count 100 --vault-id client_startup
python scripts/market_runner_v2.py --product "Your product" --vault-id client_startup
cat results/market_*.json  # Send this to client
```

### Tier 2: Secure Market (₹15L) - 3 minutes
```bash
# Enable encryption + audit
python scripts/privatevault_layer.py --vault-id client_hdfc --compliance RBI
python scripts/persona_generator_v2.py --count 500 --vault-id client_hdfc
python scripts/market_runner_v2.py --product "Your product" --vault-id client_hdfc

# Verify audit integrity (show this to client)
python scripts/privatevault_layer.py --vault-id client_hdfc --verify-audit
# Output: Integrity: VERIFIED ✅
```

### Tier 3: Governed Market (₹25L) - 5 minutes
```bash
# Add governance layer
python scripts/persona_generator_v2.py --count 500 --vault-id client_enterprise
python scripts/uaal_layer.py  # Demo governance

# Run market with governance
python scripts/market_runner_v2.py --product "Your product" --vault-id client_enterprise

# Check policy violations (show to CFO)
cat vault_audit/client_enterprise/audit_*.jsonl | grep "DENY"
```

### Tier 4: Complete Platform (₹25L-1Cr) - 10 minutes
```bash
# Full stack: Security + Governance + Optimization + Analytics
python scripts/persona_generator_v2.py --count 1000 --vault-id client_unicorn

# Cost-optimized market
python scripts/intent_engine.py  # Demo cost savings

# Run with all analytics
python scripts/market_runner_v2.py --product "Your product" --vault-id client_unicorn

# Show cost breakdown (prove 70% savings)
cat results/market_*.json | jq '.cost_analysis'
```

---

## 📊 Understanding Output

### Persona File (vaults/demo/personas/IN-PER-000001.json)
```json
{
  "persona_id": "IN-PER-000001",
  "identity": {
    "name": {"full_name": "Rahul Sharma"},
    "demographics": {"age": 32, "gender": "male"},
    "geo": {"city": "Mumbai", "tier": "tier_1"}
  },
  "dna": {
    "trust_bias": 0.42,        // Low = skeptical
    "price_sensitivity": 0.75,  // High = price matters
    "status_drive": 0.55        // Medium = some status seeking
  },
  "psychology": {
    "fear_of_scams": 0.78       // High = needs trust signals
  }
}
```

### Market Result (results/market_*.json)
```json
{
  "final_prediction": {
    "adoption_probability": 0.67,  // 67% will adopt
    "trust_probability": 0.72,      // 72% trust the product
    "confidence_level": "high",     // High confidence in prediction
    "divergence": 0.18              // Low divergence = consensus
  },
  "key_insights": [
    "High trust bias personas (>0.6) show 78% adoption",
    "Tier 2 cities more skeptical (58% vs 72% Tier 1)"
  ],
  "recommendation": "Strong signal. Proceed to limited beta in Tier 1 metros."
}
```

---

## 🎯 Common Use Cases

### Use Case 1: Test New Feature
**Question:** Should we add dark mode?
```bash
python scripts/market_runner_v2.py \
  --product "Dark mode: Eye comfort at night" \
  --vault-id test

# Output: 82% adoption (high demand!)
```

### Use Case 2: Price Point Validation
**Question:** ₹99, ₹199, or ₹399 for premium subscription?
```bash
# Test all 3 prices
for price in 99 199 399; do
  python scripts/market_runner_v2.py \
    --product "Premium subscription: Ad-free, ₹$price/month" \
    --vault-id test
done

# Compare adoption probabilities
# ₹99: 78% adoption
# ₹199: 62% adoption (optimal!)
# ₹399: 34% adoption
```

### Use Case 3: City Expansion
**Question:** Should we expand to Tier 2 cities?
```bash
# Filter personas by tier
python scripts/persona_generator_v2.py --count 200 --vault-id test
python scripts/market_runner_v2.py --product "Your product" --vault-id test

# Check adoption by tier in output
# Tier 1: 72% adoption
# Tier 2: 54% adoption (viable!)
# Tier 3: 38% adoption
```

---

## 🛠️ Troubleshooting

### Issue: "No personas found"
**Fix:** Generate personas first
```bash
python scripts/persona_generator_v2.py --count 50 --vault-id demo
```

### Issue: "ANTHROPIC_API_KEY not found"
**Fix:** API keys only needed for Tier 4. Skip for now or add:
```bash
export ANTHROPIC_API_KEY="your-key"
```

### Issue: "Market result looks wrong"
**Fix:** Check persona count (need 50+ for accuracy)
```bash
ls vaults/demo/personas/ | wc -l
# Should output: 50+
```

### Issue: "Vault audit failed"
**Fix:** Delete corrupted vault and regenerate
```bash
rm -rf vaults/demo
python scripts/persona_generator_v2.py --count 50 --vault-id demo
```

---

## 🎁 Demo Scripts

### Generate Sample Data
```bash
# Pre-populate with 30 demo personas
python scripts/gen_sample_personas.py

# Run sample market
python scripts/market_runner_v2.py \
  --product "Sample product" \
  --vault-id client_demo
```

### Health Check (Verify All Tiers Work)
```bash
# Tier 1: Base
python scripts/persona_generator.py
python scripts/market_runner.py

# Tier 2: Security
python scripts/privatevault_layer.py --vault-id test

# Tier 3: Governance
python scripts/uaal_layer.py

# Tier 4: Optimization
python scripts/intent_engine.py
```

---

## 📚 Next Steps

### For Sales Team:
1. Read [MONETIZATION.md](MONETIZATION.md) - Pricing strategy
2. Read [API_PRICING.md](API_PRICING.md) - Detailed feature matrix
3. Run demo: `python scripts/gen_sample_personas.py`
4. Show client: `results/market_*.json`

### For Engineers:
1. Read [README.md](README.md) - Full documentation
2. Run tests: `pytest tests/ -v`
3. Study code: `scripts/persona_generator.py` (start here)
4. Understand pricing: [MONETIZATION.md](MONETIZATION.md)

### For Product:
1. Review feature flags: `configs/features.yaml`
2. Check data tables: `utils/indian_data.py`
3. Validate personas: `vaults/client_demo/personas/*.json`

---

## 🚀 Start Monetizing Tomorrow

### Client Call Script (5 minutes):
1. **Show demo** (2 min):
   - Run `python scripts/gen_sample_personas.py`
   - Show persona JSON: `cat vaults/client_demo/personas/IN-PER-000001.json`
   - Show market result: `cat results/market_*.json`

2. **Explain tiers** (2 min):
   - Tier 1: ₹5L for basic (startups)
   - Tier 2: ₹15L with security (banks)
   - Tier 3: ₹25L with governance (enterprises)
   - Tier 4: ₹25L-1Cr complete (unicorns)

3. **Close** (1 min):
   - "Which tier fits your needs?"
   - "Can start in 48 hours. 50% advance."

### First Project Checklist:
- [ ] Generate 500 personas (`--count 500`)
- [ ] Run 5-round market (`--rounds 5`)
- [ ] Export result: `results/market_*.json`
- [ ] Write 10-page report (adoption + insights)
- [ ] Send invoice (50/50 split)
- [ ] Deliver in 48 hours
- [ ] Collect feedback (for testimonials)

---

## 💡 Pro Tips

### Speed up generation:
```bash
# Parallel generation (if you have multiple API keys)
for i in {1..5}; do
  python scripts/persona_generator_v2.py --count 100 --vault-id batch_$i &
done
wait
```

### Reduce costs (Tier 4):
```bash
# Enable caching + use cheaper models
export ENABLE_CACHE=true
python scripts/intent_engine.py
# Saves 70% on LLM costs!
```

### Validate accuracy:
```bash
# Backtest against known launches
python scripts/backtest_runner.py
```

---

## 📞 Support

**Questions?**
- Email: engineering@aipersona.ai
- Slack: #quickstart (for clients)
- GitHub: https://github.com/LOLA0786/AIpersona/issues

**Demo requests:** sales@aipersona.ai

---

**You're ready! Start building. 🚀**

**First client deal? DM us on Slack. We'll celebrate with you! 🎉**
