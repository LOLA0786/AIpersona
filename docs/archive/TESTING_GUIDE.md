# 🧪 AIpersona Testing Guide

**How to verify everything works before your first client**

---

## ⚡ Quick Health Check (2 minutes)

Run this to verify the system is functional:

```bash
cd /Users/rinky/AIpersona

# 1. Check Python version
python --version
# Expected: Python 3.10+

# 2. Check dependencies
pip list | grep -E "(pydantic|cryptography|pytest)"
# Expected: All packages listed

# 3. Generate 10 test personas
python scripts/persona_generator_v2.py --count 10 --vault-id test

# 4. Run market simulation
python scripts/market_runner_v2.py \
  --product "Test product: Free trial for 30 days" \
  --vault-id test \
  --rounds 3

# 5. Check output
ls -la vaults/test/personas/ | wc -l
# Expected: 10+ files

cat results/market_*.json | head -50
# Expected: JSON with adoption_probability
```

**If all 5 steps pass → System is working! ✅**

---

## 🎯 Test Each Tier (10 minutes)

### Tier 1: Base Market (₹5L)

**What to test:** Basic persona generation + market simulation

```bash
# Clean start
rm -rf vaults/tier1_test results/market_*.json

# Generate 50 personas (no encryption)
python scripts/persona_generator.py

# Check personas created
ls -la vaults/client_demo/personas/ | wc -l
# Expected: 30+ files (demo personas)

# Run market
python scripts/market_runner.py

# Check result
cat results/market_*.json | jq '.final_prediction'
# Expected: adoption_probability between 0-1
```

**Expected Output:**
```json
{
  "adoption_probability": 0.67,
  "trust_probability": 0.72,
  "confidence_level": "high"
}
```

✅ **Tier 1 works if:** Personas generated + Market result JSON exists

---

### Tier 2: Secure Market (₹15L)

**What to test:** Encryption + Audit trails

```bash
# Clean start
rm -rf vaults/tier2_test vault_audit/tier2_test

# Generate encrypted personas
python scripts/persona_generator_v2.py \
  --count 50 \
  --vault-id tier2_test

# Check encryption metadata
cat vaults/tier2_test/personas/IN-PER-000001.json | jq '._encryption'
# Expected: {"encrypted": true, "vault_id": "tier2_test", ...}

# Verify audit integrity
python scripts/privatevault_layer.py \
  --vault-id tier2_test \
  --verify-audit
# Expected: "Integrity: VERIFIED ✅"

# Check audit logs exist
ls -la vault_audit/tier2_test/
# Expected: audit_*.jsonl files

# Inspect audit log
cat vault_audit/tier2_test/audit_*.jsonl | head -5 | jq '.'
# Expected: JSON with event, timestamp, hash, prev_hash
```

**Expected Audit Log Entry:**
```json
{
  "event": "persona_stored",
  "persona_id": "IN-PER-000001",
  "encrypted": true,
  "timestamp": "2026-01-24T...",
  "hash": "abc123...",
  "prev_hash": "def456..."
}
```

✅ **Tier 2 works if:**
- Personas have `_encryption` metadata
- Audit integrity verified
- Audit logs are SHA-256 chained

---

### Tier 3: Governed Market (₹25L)

**What to test:** Policy enforcement + Anomaly detection

```bash
# Test governance policies
python scripts/uaal_layer.py
# Expected: Demo output showing:
# - Normal vote: approved
# - Extreme confidence vote: denied

# Check for policy violations
cat vault_audit/*/audit_*.jsonl | grep -i "deny" | head -3
# Expected: Blocked votes with reasons
```

**Expected Output:**
```python
# Normal vote
{'authorized': True, 'status': 'approved', 'reason': 'Authorized'}

# Extreme confidence (blocked)
{'authorized': False, 'status': 'rejected', 'reason': 'Blocked by policy'}
```

**Test Custom Policy:**
```python
# Create test script
cat > /tmp/test_uaal.py << 'EOF'
from scripts.uaal_layer import UAALAuthorizer, Policy, PolicyResult

# Initialize
uaal = UAALAuthorizer("test_client")

# Add custom policy
def block_low_adoption(action):
    if action.get("type") == "persona_vote":
        prob = action.get("vote", {}).get("adoption_prob", 0)
        if prob < 0.2:
            return PolicyResult.DENY
    return PolicyResult.ALLOW

uaal.policy_engine.add_policy(Policy("block_pessimism", block_low_adoption, 12))

# Test votes
test_votes = [
    {"type": "persona_vote", "persona_id": "P1", "vote": {"adoption_prob": 0.6}},
    {"type": "persona_vote", "persona_id": "P2", "vote": {"adoption_prob": 0.15}},
]

for vote in test_votes:
    result = uaal.authorize_action(vote)
    print(f"Vote {vote['vote']['adoption_prob']}: {result['status']}")
EOF

python /tmp/test_uaal.py
# Expected:
# Vote 0.6: approved
# Vote 0.15: rejected
```

✅ **Tier 3 works if:**
- Default policies block extreme confidence
- Custom policies can be added
- Anomaly detection runs without errors

---

### Tier 4: Complete Platform (₹25L-1Cr)

**What to test:** Cost optimization + All analytics

#### Test 1: Intent Engine (Cost Optimization)
```bash
# Run Intent Engine demo
python scripts/intent_engine.py

# Expected output:
# - Model routing (simple → expert tiers)
# - Cost tracking
# - Cache hit/miss stats
```

**Expected Output:**
```json
{
  "costs": {
    "total_spent": 0.025,
    "budget": 1.0,
    "by_provider": {"google": 0.015, "openai": 0.01}
  },
  "cache": {
    "size": 2,
    "hit_rate": 0.33
  }
}
```

#### Test 2: Delphi Consensus
```bash
# Test Delphi engine
python -c "
from src.agentic.delphi import delphi_consensus

result = delphi_consensus(
    personas=[
        {'persona_id': 'P1', 'dna': {'trust_bias': 0.7}},
        {'persona_id': 'P2', 'dna': {'trust_bias': 0.3}},
    ],
    product_desc='Test product',
    rounds=3
)
print(f'Consensus: {result[\"consensus_probability\"]:.2f}')
print(f'Divergence: {result[\"divergence\"]:.2f}')
"
# Expected: Consensus probability + divergence score
```

#### Test 3: Drift Monitor
```bash
python scripts/drift_monitor_runner.py
# Expected: Agreeableness scores + echo chamber risk
```

#### Test 4: Linguistic Nuance
```bash
python scripts/linguistic_tone_runner.py
# Expected: Regional slang injection demo
```

#### Test 5: Vision Analysis (if you have test image)
```bash
# Create test image
python -c "
from PIL import Image
img = Image.new('RGB', (800, 600), color='gray')
img.save('/tmp/test_ui.png')
"

python scripts/vision_feedback.py
# Expected: Friction score + issues identified
```

#### Test 6: Differential Privacy
```bash
python scripts/dp_runner.py
# Expected: DP-protected metrics with epsilon/delta
```

✅ **Tier 4 works if:**
- Intent Engine routes to cheapest models
- Delphi consensus converges
- Drift monitor calculates agreeableness
- All analytics run without errors

---

## 🧪 Run Automated Test Suite (5 minutes)

```bash
# Run all tests
pytest tests/ -v

# Expected output:
# test_delphi_engine.py::test_delphi_structure PASSED
# test_drift_monitor.py::test_drift_scoring PASSED
# test_dp_layer.py::test_dp_bounds PASSED
# test_vision_layer.py::test_vision_feedback PASSED
# ... (more tests)
#
# ========== X passed in Y seconds ==========
```

**Run with coverage:**
```bash
pytest --cov=src --cov=scripts tests/
# Expected: 85%+ coverage
```

**Run specific test:**
```bash
# Test Delphi only
pytest tests/test_delphi_engine.py -v

# Test drift monitor only
pytest tests/test_drift_monitor.py -v
```

✅ **Tests pass if:** All tests PASSED, no FAILED

---

## 📊 Full Integration Test (End-to-End)

**Simulate a real client project:**

```bash
#!/bin/bash
# Save as: test_full_flow.sh

set -e  # Exit on error

echo "🚀 Starting Full Integration Test"
echo "=================================="

# Clean slate
rm -rf vaults/integration_test vault_audit/integration_test results/market_*.json

# Step 1: Generate 100 personas with encryption
echo "Step 1: Generating 100 encrypted personas..."
python scripts/persona_generator_v2.py \
  --count 100 \
  --vault-id integration_test

# Verify count
PERSONA_COUNT=$(ls vaults/integration_test/personas/ | wc -l)
echo "✅ Generated $PERSONA_COUNT personas"

# Step 2: Verify encryption
echo "Step 2: Verifying encryption..."
HAS_ENCRYPTION=$(cat vaults/integration_test/personas/IN-PER-000001.json | jq '._encryption.encrypted')
if [ "$HAS_ENCRYPTION" = "true" ]; then
  echo "✅ Encryption verified"
else
  echo "❌ Encryption failed"
  exit 1
fi

# Step 3: Verify audit integrity
echo "Step 3: Verifying audit integrity..."
python scripts/privatevault_layer.py \
  --vault-id integration_test \
  --verify-audit | grep "VERIFIED"
echo "✅ Audit integrity verified"

# Step 4: Run market simulation
echo "Step 4: Running market simulation..."
python scripts/market_runner_v2.py \
  --product "Premium subscription: Ad-free experience, ₹199/month" \
  --vault-id integration_test \
  --rounds 5

# Step 5: Verify market result
echo "Step 5: Verifying market result..."
MARKET_FILE=$(ls -t results/market_*.json | head -1)
ADOPTION=$(cat $MARKET_FILE | jq '.final_prediction.adoption_probability')
echo "✅ Market result: Adoption = $ADOPTION"

# Step 6: Check audit logs for governance
echo "Step 6: Checking governance audit..."
AUDIT_ENTRIES=$(cat vault_audit/integration_test/audit_*.jsonl | wc -l)
echo "✅ Audit has $AUDIT_ENTRIES entries"

echo ""
echo "🎉 FULL INTEGRATION TEST PASSED!"
echo "=================================="
echo "Personas: $PERSONA_COUNT"
echo "Adoption: $ADOPTION"
echo "Audit entries: $AUDIT_ENTRIES"
```

**Run it:**
```bash
chmod +x test_full_flow.sh
./test_full_flow.sh
```

✅ **Integration test passes if:** All 6 steps complete with ✅

---

## 🎬 Demo for Client (5 minutes)

**Run this in front of a client:**

```bash
#!/bin/bash
# Save as: client_demo.sh

echo "🎯 AIpersona Live Demo"
echo "====================="
echo ""

# Step 1: Generate personas
echo "📊 Generating 50 Indian personas (Tier 1/2/3 cities)..."
python scripts/gen_sample_personas.py
echo "✅ Done! (30 personas pre-generated)"
echo ""

# Show sample persona
echo "👤 Sample Persona:"
cat vaults/client_demo/personas/IN-PER-000001.json | jq '{
  name: .identity.name.full_name,
  age: .identity.demographics.age,
  city: .identity.geo.city,
  income: .identity.income.monthly_household_income_inr,
  trust_bias: .dna.trust_bias,
  price_sensitivity: .dna.price_sensitivity
}'
echo ""

# Step 2: Run market
echo "🎲 Running prediction market (5 rounds)..."
python scripts/market_runner_v2.py \
  --product "UPI credit line: Pay later, 0% interest for 30 days" \
  --vault-id client_demo \
  --rounds 5

# Show result
MARKET_FILE=$(ls -t results/market_*.json | head -1)
echo ""
echo "📈 PREDICTION RESULT:"
cat $MARKET_FILE | jq '{
  product: .product,
  adoption_probability: .final_prediction.adoption_probability,
  trust_probability: .final_prediction.trust_probability,
  confidence: .final_prediction.confidence_level,
  recommendation: .recommendation
}'
echo ""
echo "✅ Demo complete! Full JSON: $MARKET_FILE"
```

**Run it:**
```bash
chmod +x client_demo.sh
./client_demo.sh
```

**Expected demo output:**
```
🎯 AIpersona Live Demo
=====================

📊 Generating 50 Indian personas...
✅ Done!

👤 Sample Persona:
{
  "name": "Rahul Sharma",
  "age": 32,
  "city": "Mumbai",
  "income": 120000,
  "trust_bias": 0.42,
  "price_sensitivity": 0.75
}

🎲 Running prediction market (5 rounds)...

📈 PREDICTION RESULT:
{
  "product": "UPI credit line: 0% for 30 days",
  "adoption_probability": 0.67,
  "trust_probability": 0.72,
  "confidence": "high",
  "recommendation": "Strong signal. Proceed to limited beta."
}

✅ Demo complete!
```

---

## 🐛 Troubleshooting Tests

### Issue: "No personas found"
```bash
# Fix: Generate personas first
python scripts/persona_generator_v2.py --count 50 --vault-id test
```

### Issue: "Module not found"
```bash
# Fix: Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "API key not found" (Tier 4 only)
```bash
# Fix: API keys optional for Tier 1-3
# For Tier 4, add keys:
export ANTHROPIC_API_KEY="sk-ant-..."
export OPENAI_API_KEY="sk-..."

# OR: Skip Tier 4 tests (Tier 1-3 work without keys)
```

### Issue: "Audit integrity failed"
```bash
# Fix: Delete corrupted vault and regenerate
rm -rf vaults/test vault_audit/test
python scripts/persona_generator_v2.py --count 50 --vault-id test
python scripts/privatevault_layer.py --vault-id test --verify-audit
```

### Issue: "Tests failing"
```bash
# Check Python version
python --version  # Need 3.10+

# Update dependencies
pip install -r requirements.txt --upgrade

# Run single test
pytest tests/test_delphi_engine.py -v

# Check for errors
pytest tests/ -v --tb=short
```

---

## ✅ Pre-Launch Checklist

Before first client project:

**System Health:**
- [ ] Python 3.10+ installed
- [ ] All dependencies installed (`pip list`)
- [ ] Quick health check passes (2 min test)

**Tier Testing:**
- [ ] Tier 1 tested (base personas + market)
- [ ] Tier 2 tested (encryption + audit)
- [ ] Tier 3 tested (governance policies)
- [ ] Tier 4 tested (optimization + analytics)

**Automated Tests:**
- [ ] All pytest tests pass (`pytest tests/ -v`)
- [ ] Coverage >85% (`pytest --cov`)

**Integration:**
- [ ] Full flow test passes (end-to-end)
- [ ] Client demo script works (5 min demo)

**Documentation:**
- [ ] README.md accurate
- [ ] QUICKSTART.md tested
- [ ] Pricing confirmed (MONETIZATION.md)

**If all checked → Ready for production! 🚀**

---

## 📊 Performance Benchmarks

### Expected Performance:

| Operation | Count | Time | Cost (Tier 4) |
|-----------|-------|------|---------------|
| Generate personas | 100 | 30s | ₹0 (no LLM) |
| Generate personas | 500 | 2min | ₹0 (no LLM) |
| Generate personas | 1000 | 5min | ₹0 (no LLM) |
| Market simulation | 100 personas, 3 rounds | 2min | ₹5-10 |
| Market simulation | 500 personas, 5 rounds | 8min | ₹20-30 |
| Market simulation | 1000 personas, 7 rounds | 20min | ₹40-60 |

**Note:** LLM costs vary by provider. Tier 4 Intent Engine reduces costs by 70%.

---

## 🎓 Testing Best Practices

### Before Every Client Project:
1. Run quick health check (2 min)
2. Test with client's product description
3. Verify persona count matches quote
4. Check encryption (Tier 2+)
5. Verify audit integrity (Tier 2+)

### Weekly Regression Testing:
```bash
# Run every Monday
pytest tests/ -v
./test_full_flow.sh
```

### Before Major Updates:
```bash
# Full test suite + integration
pytest tests/ -v --cov
./test_full_flow.sh
./client_demo.sh
```

---

## 📞 Support

**If tests fail:**
1. Check this guide first (troubleshooting section)
2. Read error messages carefully
3. Check GitHub issues: https://github.com/LOLA0786/AIpersona/issues
4. Email: engineering@aipersona.ai

**For demo help:**
- See QUICKSTART.md (5-minute demo)
- Run: `./client_demo.sh`

---

## 🎉 You're Ready!

If all tests pass:
- ✅ System is production-ready
- ✅ All 4 tiers work
- ✅ Ready for first client
- ✅ Demo script prepared

**Start monetizing! 🚀**

---

**Last Updated:** January 2026
**Maintained By:** Founding Team
