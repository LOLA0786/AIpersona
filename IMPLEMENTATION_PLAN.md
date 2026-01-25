# 🛠️ Implementation Plan for Platform Features

**How to build & test Tier 5 features (Q2 2026)**

---

## 🎯 Priority Features for Q2 2026

Based on pricing impact and feasibility:

| Feature | Pricing Impact | Complexity | Time | Priority |
|---------|----------------|------------|------|----------|
| **OPS Standard** | +₹10L | Low | 2 weeks | P0 |
| **Bayesian Simulation** | +₹15L | Medium | 4 weeks | P0 |
| **Real Data Loops** | +₹20L | High | 6 weeks | P0 |
| **REST API** | +₹10L | Medium | 4 weeks | P1 |
| **Industry Modules** | +₹20-2Cr | Medium | 3 weeks each | P1 |

**Total time for P0:** 12 weeks (Q2 2026)
**Total time for P1:** +7 weeks (Q3 2026)

---

## 📦 Feature 1: Open Persona Specification (OPS)

**Goal:** Create industry standard format

### Implementation Steps:

#### Step 1: Define Schema (Week 1)
```bash
# Create OPS schema file
touch src/ops/schema.py

# Define Pydantic models
```

```python
# src/ops/schema.py
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class OPSMetadata(BaseModel):
    created_at: datetime
    updated_at: datetime
    created_by: str
    region: str
    language: str
    tags: List[str]

class OPSDemographics(BaseModel):
    age: int
    age_range: str
    gender: str
    education: str
    occupation: str
    industry: str

class OPSDNA(BaseModel):
    trust_bias: float = Field(ge=0, le=1)
    skepticism_index: float = Field(ge=0, le=1)
    price_sensitivity: float = Field(ge=0, le=1)
    status_drive: float = Field(ge=0, le=1)
    convenience_drive: float = Field(ge=0, le=1)
    brand_loyalty: float = Field(ge=0, le=1)
    ad_susceptibility: float = Field(ge=0, le=1)
    switching_likelihood: float = Field(ge=0, le=1)

class OPSPersona(BaseModel):
    ops_version: str = "1.0"
    persona_id: str
    metadata: OPSMetadata
    profile: Dict  # Full profile
    behavior: Dict  # Including DNA
    cognition: Dict
    goals: Dict
    signals: Dict
    context: Dict

    class Config:
        json_schema_extra = {
            "example": {
                "ops_version": "1.0",
                "persona_id": "IN-PER-000001",
                # ... full example
            }
        }
```

#### Step 2: Converter (Week 1)
```python
# src/ops/converter.py
from scripts.persona_generator import PersonaGenerator
from src.ops.schema import OPSPersona

class OPSConverter:
    @staticmethod
    def aipersona_to_ops(persona: Dict) -> OPSPersona:
        """Convert AIpersona format to OPS format"""
        return OPSPersona(
            ops_version="1.0",
            persona_id=persona["persona_id"],
            metadata={
                "created_at": datetime.utcnow(),
                "created_by": "aipersona-engine",
                "region": "india",
                "language": "en-IN",
                "tags": ["fintech", "tier1"]
            },
            profile={
                "role": persona.get("persona_type", "generic"),
                "demographics": persona["identity"]["demographics"],
                # ... map all fields
            },
            behavior={
                "dna": persona["dna"],
                # ... map patterns
            },
            # ... map rest
        )

    @staticmethod
    def ops_to_aipersona(ops_persona: OPSPersona) -> Dict:
        """Convert OPS format back to AIpersona format"""
        # Reverse mapping
        pass
```

#### Step 3: Validator (Week 1)
```python
# src/ops/validator.py
from src.ops.schema import OPSPersona
from typing import List, Tuple

class OPSValidator:
    @staticmethod
    def validate(persona_json: Dict) -> Tuple[bool, List[str]]:
        """Validate persona against OPS v1.0"""
        errors = []

        try:
            ops_persona = OPSPersona(**persona_json)
            return True, []
        except Exception as e:
            errors.append(str(e))
            return False, errors

    @staticmethod
    def validate_batch(personas: List[Dict]) -> Dict:
        """Validate multiple personas"""
        results = {
            "total": len(personas),
            "valid": 0,
            "invalid": 0,
            "errors": []
        }

        for persona in personas:
            valid, errors = OPSValidator.validate(persona)
            if valid:
                results["valid"] += 1
            else:
                results["invalid"] += 1
                results["errors"].extend(errors)

        return results
```

#### Step 4: Export CLI (Week 2)
```bash
# Add export command to CLI
python3 -m aipersona export-ops --vault-id client_hdfc --output hdfc_personas.json
```

```python
# scripts/ops_exporter.py
import argparse
import json
from pathlib import Path
from src.ops.converter import OPSConverter
from scripts.privatevault_layer import VaultManager

def export_to_ops(vault_id: str, output_file: str):
    """Export all personas from vault to OPS format"""
    vault = VaultManager(vault_id=vault_id)

    # Load all personas
    persona_files = Path(f"vaults/{vault_id}/personas").glob("*.json")

    ops_personas = []
    for pfile in persona_files:
        with open(pfile) as f:
            persona = json.load(f)
            # Decrypt if encrypted
            if vault.encryption_enabled:
                persona = vault.encryption.decrypt_persona(persona)
            # Convert to OPS
            ops_persona = OPSConverter.aipersona_to_ops(persona)
            ops_personas.append(ops_persona.dict())

    # Write OPS export
    with open(output_file, 'w') as f:
        json.dump({
            "ops_version": "1.0",
            "export_date": datetime.utcnow().isoformat(),
            "vault_id": vault_id,
            "personas": ops_personas
        }, f, indent=2)

    print(f"✅ Exported {len(ops_personas)} personas to {output_file}")
```

### Testing OPS:
```bash
# Test 1: Convert existing persona
PYTHONPATH=. python3 << EOF
from src.ops.converter import OPSConverter
import json

with open('vaults/client_demo/personas/IN-PER-000001.json') as f:
    persona = json.load(f)

ops_persona = OPSConverter.aipersona_to_ops(persona)
print(ops_persona.json(indent=2))
EOF

# Test 2: Validate OPS persona
python3 -m src.ops.validator vaults/client_demo/personas/IN-PER-000001.json

# Test 3: Export full vault
python3 scripts/ops_exporter.py --vault-id client_demo --output demo_ops.json
```

**Deliverable:** OPS export feature ready

---

## 📦 Feature 2: Bayesian Market Simulations

**Goal:** Add probabilistic reasoning to market predictions

### Implementation Steps:

#### Step 1: Bayesian Update Logic (Week 1-2)
```python
# src/bayesian/updater.py
import numpy as np
from scipy import stats

class BayesianMarketSimulator:
    def __init__(self, prior_mean=0.5, prior_std=0.15):
        """Initialize with prior belief"""
        self.prior_mean = prior_mean
        self.prior_std = prior_std

    def update_belief(self, prior_mean, prior_std, new_evidence, evidence_weight):
        """Bayesian update: P(adopt | evidence) ∝ P(evidence | adopt) * P(adopt)"""

        # Likelihood of evidence
        likelihood_mean = new_evidence
        likelihood_std = 0.1

        # Posterior calculation (conjugate prior)
        posterior_precision = (1 / prior_std**2) + (evidence_weight / likelihood_std**2)
        posterior_std = np.sqrt(1 / posterior_precision)

        posterior_mean = posterior_std**2 * (
            (prior_mean / prior_std**2) +
            (evidence_weight * likelihood_mean / likelihood_std**2)
        )

        return posterior_mean, posterior_std

    def run_market_with_uncertainty(self, personas, product, rounds=5):
        """Run market with Bayesian updating and confidence intervals"""

        # Initialize belief
        belief_mean = self.prior_mean
        belief_std = self.prior_std

        round_results = []

        for round_num in range(1, rounds + 1):
            # Simulate votes with current belief
            votes = []
            for persona in personas:
                vote_prob = self._generate_vote_with_uncertainty(
                    persona, product, belief_mean, belief_std
                )
                votes.append(vote_prob)

            # Calculate round statistics
            round_mean = np.mean(votes)
            round_std = np.std(votes)

            # Bayesian update
            belief_mean, belief_std = self.update_belief(
                prior_mean=belief_mean,
                prior_std=belief_std,
                new_evidence=round_mean,
                evidence_weight=len(votes) / 100  # Weight by sample size
            )

            # Calculate confidence interval
            ci_95 = stats.norm.interval(0.95, loc=belief_mean, scale=belief_std)

            round_results.append({
                "round": round_num,
                "mean": round_mean,
                "belief_mean": belief_mean,
                "belief_std": belief_std,
                "confidence_interval_95": {
                    "lower": ci_95[0],
                    "upper": ci_95[1]
                },
                "votes": votes
            })

        # Final prediction with uncertainty
        final_result = {
            "final_prediction": {
                "adoption_probability": belief_mean,
                "confidence_interval_95": {
                    "lower": ci_95[0],
                    "upper": ci_95[1]
                },
                "optimistic_case": ci_95[1],
                "base_case": belief_mean,
                "pessimistic_case": ci_95[0],
                "uncertainty": belief_std,
                "confidence_level": self._classify_confidence(belief_std)
            },
            "round_history": round_results,
            "divergence": np.max(votes) - np.min(votes)
        }

        return final_result

    def _classify_confidence(self, std):
        """Classify confidence based on standard deviation"""
        if std < 0.05:
            return "very_high"
        elif std < 0.10:
            return "high"
        elif std < 0.15:
            return "medium"
        else:
            return "low"

    def _generate_vote_with_uncertainty(self, persona, product, belief_mean, belief_std):
        """Generate vote with uncertainty"""
        # Use persona DNA + current belief
        base_prob = persona["dna"]["trust_bias"] * belief_mean
        # Add noise
        vote_prob = np.clip(
            np.random.normal(base_prob, belief_std),
            0, 1
        )
        return vote_prob
```

#### Step 2: Integrate with Market Runner (Week 2-3)
```python
# scripts/market_runner_v3.py (Bayesian version)
import argparse
from src.bayesian.updater import BayesianMarketSimulator
from scripts.privatevault_layer import VaultManager

def run_bayesian_market(vault_id, product, rounds=5):
    """Run market with Bayesian inference"""

    # Load personas
    vault = VaultManager(vault_id=vault_id)
    personas = load_personas_from_vault(vault)

    # Initialize Bayesian simulator
    simulator = BayesianMarketSimulator(prior_mean=0.5, prior_std=0.15)

    # Run market
    result = simulator.run_market_with_uncertainty(personas, product, rounds)

    # Save result
    save_result(result)

    # Print summary
    print(f"""
    📈 BAYESIAN MARKET RESULT:

    Adoption Probability: {result['final_prediction']['adoption_probability']:.0%}
    95% Confidence Interval: [{result['final_prediction']['confidence_interval_95']['lower']:.0%}, {result['final_prediction']['confidence_interval_95']['upper']:.0%}]

    Scenarios:
      - Optimistic: {result['final_prediction']['optimistic_case']:.0%}
      - Base case: {result['final_prediction']['base_case']:.0%}
      - Pessimistic: {result['final_prediction']['pessimistic_case']:.0%}

    Confidence: {result['final_prediction']['confidence_level'].upper()}
    Divergence: {result['divergence']:.0%}
    """)
```

### Testing Bayesian Simulation:
```bash
# Test with existing personas
PYTHONPATH=. python3 scripts/market_runner_v3.py \
  --vault-id client_demo \
  --product "UPI credit line: 0% for 30 days" \
  --rounds 5

# Expected output:
# Adoption: 67% ± 8% (95% CI: [59%, 75%])
# Optimistic: 75%
# Base: 67%
# Pessimistic: 59%
# Confidence: HIGH
```

**Deliverable:** Bayesian forecasting ready

---

## 📦 Feature 3: Real Data Feedback Loops

**Goal:** Integrate actual pilot data to improve predictions

### Implementation Steps:

#### Step 1: Feedback Data Schema (Week 1)
```python
# src/feedback/schema.py
from pydantic import BaseModel
from datetime import datetime
from typing import List

class PilotFeedback(BaseModel):
    """Schema for real pilot/launch data"""
    feedback_id: str
    market_id: str  # Original prediction
    product_id: str
    pilot_start: datetime
    pilot_end: datetime
    actual_adoption: float  # 0-1
    actual_trust: float  # 0-1
    sample_size: int
    segment_breakdown: Dict[str, float]  # By persona segment
    notes: str

class PersonaAccuracy(BaseModel):
    """Track persona prediction accuracy"""
    persona_id: str
    predicted_adoption: float
    actual_adoption: float
    error: float
    adjustments: Dict  # DNA adjustments needed
```

#### Step 2: Feedback Integration (Week 2-3)
```python
# src/feedback/integrator.py
import numpy as np
from typing import List

class FeedbackIntegrator:
    def __init__(self, vault_id):
        self.vault_id = vault_id
        self.feedback_history = []

    def submit_feedback(self, feedback: PilotFeedback):
        """Submit actual pilot results"""
        self.feedback_history.append(feedback)

        # Calculate prediction error
        original_prediction = self._load_original_prediction(feedback.market_id)
        error = feedback.actual_adoption - original_prediction['adoption_probability']

        print(f"""
        📊 FEEDBACK RECEIVED:

        Original Prediction: {original_prediction['adoption_probability']:.0%}
        Actual Result: {feedback.actual_adoption:.0%}
        Error: {error:+.0%}

        Status: {'✅ Within range' if abs(error) < 0.10 else '⚠️ Needs tuning'}
        """)

        # If error is large, tune personas
        if abs(error) > 0.10:
            self._tune_personas(error, feedback)

    def _tune_personas(self, error, feedback):
        """Adjust persona DNA based on real data"""
        # Load personas used in prediction
        personas = self._load_personas_from_market(feedback.market_id)

        adjustments = {}
        for persona in personas:
            # Calculate adjustment factor
            adjustment_factor = error * 0.3  # Conservative adjustment

            # Adjust DNA parameters
            new_dna = dict(persona['dna'])
            new_dna['trust_bias'] = np.clip(
                new_dna['trust_bias'] + adjustment_factor,
                0, 1
            )

            adjustments[persona['persona_id']] = {
                "old_trust_bias": persona['dna']['trust_bias'],
                "new_trust_bias": new_dna['trust_bias'],
                "adjustment": adjustment_factor
            }

            # Update persona in vault
            self._update_persona_dna(persona['persona_id'], new_dna)

        print(f"✅ Tuned {len(adjustments)} personas")
        return adjustments

    def get_accuracy_report(self):
        """Generate accuracy tracking report"""
        if not self.feedback_history:
            return {"message": "No feedback data yet"}

        errors = [
            abs(f.actual_adoption - self._load_original_prediction(f.market_id)['adoption_probability'])
            for f in self.feedback_history
        ]

        report = {
            "total_predictions": len(self.feedback_history),
            "mean_absolute_error": np.mean(errors),
            "accuracy_within_10pct": sum(1 for e in errors if e < 0.10) / len(errors),
            "accuracy_within_5pct": sum(1 for e in errors if e < 0.05) / len(errors),
            "improvement_over_time": self._calculate_improvement_trend(errors)
        }

        return report
```

#### Step 3: Feedback CLI (Week 3-4)
```bash
# Submit feedback
python3 -m aipersona submit-feedback \
  --market-id MKT_20260120 \
  --actual-adoption 0.71 \
  --actual-trust 0.75 \
  --sample-size 1000 \
  --notes "Pilot in Mumbai successful"

# View accuracy report
python3 -m aipersona accuracy-report --vault-id client_hdfc
```

### Testing Feedback Loop:
```python
# test_feedback.py
from src.feedback.integrator import FeedbackIntegrator, PilotFeedback
from datetime import datetime

# 1. Run initial prediction
result = run_bayesian_market("test_vault", "Test product", rounds=5)
print(f"Predicted: {result['final_prediction']['adoption_probability']:.0%}")

# 2. Simulate pilot (actual adoption = 71%)
feedback = PilotFeedback(
    feedback_id="FB001",
    market_id=result['market_id'],
    product_id="PROD001",
    pilot_start=datetime(2026, 2, 1),
    pilot_end=datetime(2026, 3, 1),
    actual_adoption=0.71,
    actual_trust=0.75,
    sample_size=1000,
    segment_breakdown={"tier1": 0.75, "tier2": 0.68},
    notes="Mumbai pilot successful"
)

# 3. Submit feedback
integrator = FeedbackIntegrator("test_vault")
integrator.submit_feedback(feedback)

# 4. Re-run prediction (should be closer to 71% now)
result2 = run_bayesian_market("test_vault", "Test product", rounds=5)
print(f"Re-predicted: {result2['final_prediction']['adoption_probability']:.0%}")

# Expected: Should move from 67% → ~69-70% (closer to actual 71%)
```

**Deliverable:** Real data feedback loops working

---

## 🧪 Testing Strategy

### Unit Tests
```python
# tests/test_ops.py
def test_ops_converter():
    persona = load_sample_persona()
    ops_persona = OPSConverter.aipersona_to_ops(persona)
    assert ops_persona.ops_version == "1.0"
    assert ops_persona.persona_id == persona["persona_id"]

# tests/test_bayesian.py
def test_bayesian_update():
    sim = BayesianMarketSimulator()
    posterior_mean, posterior_std = sim.update_belief(0.5, 0.15, 0.7, 1.0)
    assert 0.5 < posterior_mean < 0.7  # Should move toward evidence
    assert posterior_std < 0.15  # Uncertainty should decrease

# tests/test_feedback.py
def test_feedback_integration():
    integrator = FeedbackIntegrator("test")
    feedback = create_test_feedback()
    integrator.submit_feedback(feedback)
    report = integrator.get_accuracy_report()
    assert report['total_predictions'] == 1
```

### Integration Tests
```bash
# Test full Tier 5 workflow
./test_tier5_workflow.sh
```

```bash
#!/bin/bash
# test_tier5_workflow.sh

echo "🧪 Testing Tier 5 Features"

# 1. Generate personas with OPS export
python3 scripts/persona_generator_v2.py --count 100 --vault-id tier5_test
python3 scripts/ops_exporter.py --vault-id tier5_test --output tier5_ops.json

# 2. Run Bayesian market
python3 scripts/market_runner_v3.py \
  --vault-id tier5_test \
  --product "Test product" \
  --rounds 7

# 3. Submit feedback
python3 -m aipersona submit-feedback \
  --market-id $(cat results/market_*.json | jq -r '.market_id') \
  --actual-adoption 0.72 \
  --sample-size 500

# 4. Re-run prediction
python3 scripts/market_runner_v3.py \
  --vault-id tier5_test \
  --product "Test product" \
  --rounds 7

# 5. Generate accuracy report
python3 -m aipersona accuracy-report --vault-id tier5_test

echo "✅ Tier 5 workflow complete!"
```

---

## 📊 Success Metrics

### OPS Standard:
- [ ] Schema validated with 100+ personas
- [ ] Export works for all vaults
- [ ] Converters tested (CSV, YAML → OPS)
- [ ] Published on GitHub (100+ stars target)

### Bayesian Simulations:
- [ ] Confidence intervals calculated correctly
- [ ] Uncertainty decreases with more rounds
- [ ] Predictions within ±10% of actual (80% of cases)

### Real Data Loops:
- [ ] Feedback submission works
- [ ] Persona tuning improves accuracy
- [ ] Accuracy report generates correctly
- [ ] Mean Absolute Error < 0.08 after 5 feedback cycles

---

## 🚀 Next: Q3 2026 Features

After Tier 5 is stable:

1. **REST API** (4 weeks)
2. **Python/Node SDKs** (2 weeks)
3. **Figma Plugin** (3 weeks)
4. **Industry Modules** (3 weeks each)

---

**Questions?** engineering@aipersona.ai
