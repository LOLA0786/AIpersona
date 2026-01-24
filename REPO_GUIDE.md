# 📖 AIpersona Repository Guide

**For Engineers Joining 13-17 Months From Now**

Welcome! This guide helps you understand the repository structure in 10 minutes.

---

## 🎯 What Is This Repo?

AIpersona generates fake Indian personas and predicts product adoption using AI simulation markets.

**Business Model:** SaaS product with 4 pricing tiers (₹5L to ₹1Cr per project)
**Tech Stack:** Python 3.10+, cryptography, pydantic, pytest
**Revenue:** ₹8-10 Crore target (FY 2026-27)
**Margin:** 75-85% at scale

---

## 📂 Repository Structure (One-Page View)

```
AIpersona/
│
├── 📄 README.md              ⭐ START HERE (setup & features)
├── 📄 QUICKSTART.md          ⚡ Get first prediction in 5 min
├── 📄 MONETIZATION.md        💰 Complete pricing strategy
├── 📄 API_PRICING.md         📊 Feature matrix & tier details
├── 📄 INTEGRATION.md         🔗 How 4 repos integrate
├── 📄 CHANGELOG.md           📝 Version history
├── 📄 REPO_GUIDE.md          📖 This file (navigation guide)
│
├── 📁 scripts/               🎮 CLI ENTRY POINTS (run these!)
│   ├── persona_generator.py      # Tier 1: Generate personas
│   ├── persona_generator_v2.py   # Tier 2: Secure generation
│   ├── market_runner.py          # Tier 1: Run market
│   ├── market_runner_v2.py       # Tier 4: Delphi market
│   ├── privatevault_layer.py     # Tier 2: Security demo
│   ├── uaal_layer.py             # Tier 3: Governance demo
│   ├── intent_engine.py          # Tier 4: Optimization demo
│   ├── gen_sample_personas.py    # Generate demo data
│   └── ...                       # Other utilities
│
├── 📁 src/                   🧠 CORE MODULES
│   ├── agentic/                  # Delphi consensus (Tier 4)
│   │   └── delphi.py             # Multi-round debate
│   ├── monitoring/               # Quality assurance (Tier 4)
│   │   └── drift_monitor.py      # Echo chamber detection
│   ├── linguistics/              # Regional authenticity (Tier 4)
│   │   ├── tone_engine.py        # Tone adjustment
│   │   └── slang.py              # Regional slang injection
│   ├── vision/                   # UI analysis (Tier 4)
│   │   └── ui_vision.py          # Friction scoring
│   ├── privacy/                  # Compliance (Tier 4)
│   │   ├── dp.py                 # Differential privacy
│   │   └── extractors.py         # Metric extraction
│   ├── backtesting/              # Validation (Tier 4)
│   │   └── engine.py             # Historical testing
│   ├── extensions/               # Plugin framework
│   │   ├── base.py               # Extension contract
│   │   ├── runner.py             # Extension executor
│   │   └── persona_media_kit/    # Media generation (stub)
│   └── utils/                    # Shared utilities
│       └── feature_flags.py      # Feature flag system
│
├── 📁 tests/                 ✅ TEST SUITE (85%+ coverage)
│   ├── test_delphi_engine.py     # Consensus tests
│   ├── test_drift_monitor.py     # Drift detection tests
│   ├── test_dp_layer.py          # Privacy tests
│   ├── test_vision_layer.py      # Vision tests
│   ├── test_linguistic_nuance.py # Linguistics tests
│   └── ...                       # More tests
│
├── 📁 utils/                 📊 DATA TABLES
│   └── indian_data.py            # Cities, names, income bands
│
├── 📁 configs/               ⚙️ CONFIGURATION
│   └── features.yaml             # Feature flags
│
├── 📁 vaults/                🔒 CLIENT DATA (encrypted)
│   └── client_*/personas/*.json  # Persona files per client
│
├── 📁 vault_audit/           📝 AUDIT LOGS (immutable)
│   └── client_*/audit_*.jsonl    # WORM audit trail
│
├── 📁 results/               📈 MARKET OUTPUTS
│   └── market_*.json             # Prediction results
│
├── 📁 data/                  💾 GROUND TRUTH (backtesting)
│
├── 📄 requirements.txt       📦 Python dependencies
├── 📄 Dockerfile             🐳 Container config
├── 📄 Makefile               🔨 Build commands
└── 📄 setup.sh               🚀 Setup script
```

---

## 🗺️ Navigation Map (Where to Find What)

### Understanding the Business
| Question | Read This |
|----------|-----------|
| What does this do? | [README.md](README.md) - Overview section |
| How much do we charge? | [MONETIZATION.md](MONETIZATION.md) |
| What's in each tier? | [API_PRICING.md](API_PRICING.md) - Feature matrix |
| Why 4 tiers? | [MONETIZATION.md](MONETIZATION.md) - Revenue model |
| How to sell? | [API_PRICING.md](API_PRICING.md) - Upsell playbook |

### Understanding the Code
| Question | Read This |
|----------|-----------|
| Where's the persona generator? | `scripts/persona_generator.py` |
| How does market simulation work? | `scripts/market_runner.py:200-300` |
| How does encryption work? | `scripts/privatevault_layer.py:42-74` |
| How does governance work? | `scripts/uaal_layer.py:76-116` |
| How does LLM routing work? | `scripts/intent_engine.py:32-89` |
| How does Delphi consensus work? | `src/agentic/delphi.py` |
| Where's the data tables? | `utils/indian_data.py` |

### Understanding the Architecture
| Question | Read This |
|----------|-----------|
| How do layers integrate? | [INTEGRATION.md](INTEGRATION.md) |
| What's the tech stack? | [README.md](README.md) - Architecture section |
| How does vault isolation work? | `scripts/privatevault_layer.py:180-248` |
| How does policy engine work? | `scripts/uaal_layer.py:25-39` |

### Running the Code
| Question | Read This |
|----------|-----------|
| How to install? | [QUICKSTART.md](QUICKSTART.md) |
| How to run first prediction? | [QUICKSTART.md](QUICKSTART.md) - Your First Prediction |
| How to test all tiers? | [QUICKSTART.md](QUICKSTART.md) - Demo by Tier |
| How to run tests? | [README.md](README.md) - Testing section |

---

## 🎯 Common Tasks

### Task: Generate Personas for Client
```bash
# Tier 1 (no encryption)
python scripts/persona_generator.py

# Tier 2+ (with encryption)
python scripts/persona_generator_v2.py \
  --count 500 \
  --vault-id client_hdfc
```

**Output:** `vaults/client_hdfc/personas/IN-PER-*.json`

---

### Task: Run Market Simulation
```bash
# Basic market (Tier 1-3)
python scripts/market_runner_v2.py \
  --product "UPI credit line: 0% for 30 days" \
  --rounds 5 \
  --vault-id client_hdfc
```

**Output:** `results/market_20260124_*.json`

---

### Task: Verify Security (Tier 2)
```bash
# Check vault encryption
python scripts/privatevault_layer.py \
  --vault-id client_hdfc \
  --verify-audit
```

**Output:** "Integrity: VERIFIED ✅"

---

### Task: Check Governance (Tier 3)
```bash
# View policy violations
cat vault_audit/client_hdfc/audit_*.jsonl | grep "DENY"
```

**Output:** List of blocked votes with reasons

---

### Task: Analyze Costs (Tier 4)
```bash
# Run cost-optimized market
python scripts/intent_engine.py

# View breakdown
cat results/market_*.json | jq '.cost_analysis'
```

**Output:** Cost savings percentage & breakdown by provider

---

### Task: Run All Tests
```bash
# Full test suite
pytest tests/ -v

# Specific test
pytest tests/test_delphi_engine.py -v

# With coverage
pytest --cov=src --cov=scripts tests/
```

**Output:** Test results (85%+ coverage)

---

## 🧩 How the Pieces Fit Together

### Tier 1: Base Market (₹5L)
```
persona_generator.py → market_runner.py → results/market_*.json
```

**Files Used:**
- `scripts/persona_generator.py`
- `scripts/market_runner.py`
- `utils/indian_data.py` (data tables)

---

### Tier 2: Secure Market (₹15L)
```
persona_generator_v2.py → privatevault_layer.py → market_runner.py → encrypted results
                              (encryption)            (audit logs)
```

**Files Used:**
- `scripts/persona_generator_v2.py`
- `scripts/privatevault_layer.py` (VaultManager, VaultEncryption, WORMAuditLog)
- `vaults/client_*/personas/*.json` (encrypted)
- `vault_audit/client_*/audit_*.jsonl` (immutable logs)

---

### Tier 3: Governed Market (₹25L)
```
persona_generator_v2.py → privatevault_layer.py → market_runner.py → uaal_layer.py → results
                              (encryption)            (simulation)      (governance)
```

**Files Used:**
- All Tier 2 files +
- `scripts/uaal_layer.py` (UAALAuthorizer, PolicyEngine, AnomalyDetector)

---

### Tier 4: Complete Platform (₹25L-1Cr)
```
persona_generator_v2.py → privatevault_layer.py → intent_engine.py → market_runner_v2.py
                              (encryption)           (optimization)     (Delphi)
                                                                           ↓
                          drift_monitor.py ← ← ← ← ← ← ← ← ← ← ← ← ← ← results
                          (echo chamber)
                          linguistics/ (regional slang)
                          vision/ (UI friction)
                          privacy/dp.py (differential privacy)
                          backtesting/ (validation)
```

**Files Used:**
- All Tier 3 files +
- `scripts/intent_engine.py` (ModelRouter, CostOptimizer, ResponseCache)
- `scripts/market_runner_v2.py` (Delphi consensus)
- `src/agentic/delphi.py`
- `src/monitoring/drift_monitor.py`
- `src/linguistics/` (tone_engine.py, slang.py)
- `src/vision/ui_vision.py`
- `src/privacy/dp.py`
- `src/backtesting/engine.py`

---

## 💰 Revenue Formula (Memorize This)

```
Base Cost = LLM_API_costs + Engineering_time + Ops

Tier 1: ₹5L revenue - ₹2L cost = ₹3L profit (60% margin)
Tier 2: ₹15L revenue - ₹4.5L cost = ₹10.5L profit (70% margin)
Tier 3: ₹25L revenue - ₹6L cost = ₹19L profit (75% margin)
Tier 4: ₹50L revenue - ₹9L cost = ₹41L profit (82% margin)

Target: 75-85% margin at scale
```

**Why margins improve:**
- Tier 2: +₹10L for encryption (one-time setup)
- Tier 3: +₹10L for governance (one-time setup)
- Tier 4: +₹0-75L for scale (variable) + 70% LLM savings via Intent Engine

---

## 🔍 Debugging Guide

### Issue: Code not working?
1. Check Python version: `python --version` (need 3.10+)
2. Reinstall deps: `pip install -r requirements.txt`
3. Run tests: `pytest tests/ -v`

### Issue: Personas look wrong?
1. Check data tables: `cat utils/indian_data.py`
2. Verify count: `ls vaults/*/personas/ | wc -l`
3. Read sample: `cat vaults/client_demo/personas/IN-PER-000001.json`

### Issue: Market result incorrect?
1. Check persona count (need 50+)
2. Check round count (3-7 optimal)
3. Verify product description is clear
4. Run backtest: `python scripts/backtest_runner.py`

### Issue: Encryption broken?
1. Delete vault: `rm -rf vaults/test`
2. Regenerate: `python scripts/persona_generator_v2.py --count 50 --vault-id test`
3. Verify: `python scripts/privatevault_layer.py --vault-id test --verify-audit`

### Issue: Tests failing?
1. Update deps: `pip install -r requirements.txt --upgrade`
2. Check Python version: `python --version`
3. Run single test: `pytest tests/test_delphi_engine.py -v`
4. Check logs: `cat *.log`

---

## 🎓 Learning Path (For New Engineers)

### Day 1: Understand Business
- [ ] Read [README.md](README.md) (overview)
- [ ] Read [MONETIZATION.md](MONETIZATION.md) (pricing)
- [ ] Run demo: `python scripts/gen_sample_personas.py`

### Day 2: Understand Code
- [ ] Study `scripts/persona_generator.py` (how personas are made)
- [ ] Study `scripts/market_runner.py` (how markets work)
- [ ] Study `utils/indian_data.py` (data tables)

### Day 3: Understand Security
- [ ] Study `scripts/privatevault_layer.py` (encryption & audit)
- [ ] Generate encrypted personas: `python scripts/persona_generator_v2.py --count 50 --vault-id test`
- [ ] Verify audit: `python scripts/privatevault_layer.py --vault-id test --verify-audit`

### Day 4: Understand Governance
- [ ] Study `scripts/uaal_layer.py` (policies & anomalies)
- [ ] Run demo: `python scripts/uaal_layer.py`
- [ ] Check audit logs: `cat vault_audit/*/audit_*.jsonl`

### Day 5: Understand Optimization
- [ ] Study `scripts/intent_engine.py` (routing & caching)
- [ ] Study `src/agentic/delphi.py` (consensus)
- [ ] Run demo: `python scripts/intent_engine.py`

### Week 2: Run Full Stack
- [ ] Generate 500 personas with encryption
- [ ] Run Delphi market with governance
- [ ] Analyze cost savings
- [ ] Write test report

### Week 3: Contribute
- [ ] Fix a bug (check GitHub issues)
- [ ] Add a test (improve coverage)
- [ ] Update docs (if something unclear)

---

## 📊 Key Metrics to Track

### Engineering Metrics:
- **Test Coverage:** 85%+ (run `pytest --cov`)
- **Delivery Time:** 48-72 hours per project
- **Cost per Persona:** ₹200-500 (LLM API costs)
- **Cache Hit Rate:** 60-80% (Tier 4)

### Business Metrics:
- **Revenue per Project:** ₹5L-1Cr (by tier)
- **Margin:** 75-85% target
- **Client Satisfaction:** NPS 50+ target
- **Repeat Rate:** 60%+ (clients come back)

---

## 🚀 Deployment Checklist

Before launching a client project:
- [ ] Confirm tier (1, 2, 3, or 4)
- [ ] Set up vault: `python scripts/privatevault_layer.py --vault-id client_name`
- [ ] Generate personas: `python scripts/persona_generator_v2.py --count X --vault-id client_name`
- [ ] Run market: `python scripts/market_runner_v2.py --product "..." --vault-id client_name`
- [ ] Verify audit (Tier 2+): `--verify-audit`
- [ ] Export results: `results/market_*.json`
- [ ] Write report (use template)
- [ ] Send invoice (50/50 split)
- [ ] Collect feedback

---

## 📞 Who to Ask

### Questions About:
- **Pricing/Sales:** Read [MONETIZATION.md](MONETIZATION.md) or ask sales team
- **Features/Tiers:** Read [API_PRICING.md](API_PRICING.md)
- **Code/Bugs:** Check tests first (`pytest tests/ -v`), then ask engineering team
- **Deployment:** Read [README.md](README.md) - Deployment section
- **Architecture:** Read [INTEGRATION.md](INTEGRATION.md)

### Contact:
- **Engineering:** engineering@aipersona.ai
- **Sales:** sales@aipersona.ai
- **Slack:** #aipersona (for urgent issues)

---

## 🎁 Bonus: Useful Commands

```bash
# Quick health check
make health-check  # (if Makefile exists)

# Or manual:
python scripts/persona_generator.py && \
python scripts/market_runner.py && \
python scripts/privatevault_layer.py --vault-id test && \
python scripts/uaal_layer.py && \
python scripts/intent_engine.py

# Generate demo data
python scripts/gen_sample_personas.py

# Run all tests
pytest tests/ -v

# Check coverage
pytest --cov=src --cov=scripts tests/

# Clean up
rm -rf vaults/test vault_audit/test results/market_*.json

# Backup client data
tar -czf backup_client_hdfc.tar.gz vaults/client_hdfc vault_audit/client_hdfc

# View recent market results
ls -lt results/ | head -5
```

---

## 🎯 Summary (TL;DR)

**Repo in 3 sentences:**
1. AIpersona generates fake Indian personas and predicts product adoption via AI markets
2. 4 pricing tiers: ₹5L (base), ₹15L (secure), ₹25L (governed), ₹25L-1Cr (complete)
3. Core code in `scripts/`, tests in `tests/`, docs in `*.md` files

**Key files:**
- `README.md` - Start here
- `MONETIZATION.md` - Pricing strategy
- `scripts/persona_generator.py` - Generate personas
- `scripts/market_runner.py` - Run markets
- `utils/indian_data.py` - Data tables

**Revenue formula:**
```
Revenue = Tier price (₹5L to ₹1Cr)
Cost = LLM + Engineering + Ops
Margin = 75-85% target
```

**To run:**
```bash
python scripts/persona_generator_v2.py --count 50 --vault-id demo
python scripts/market_runner_v2.py --product "Your product" --vault-id demo
cat results/market_*.json
```

---

**Welcome to the team! Start exploring. 🚀**

**Questions? Read the docs first, then ask. We're here to help! 💪**
