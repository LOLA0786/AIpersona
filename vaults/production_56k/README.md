# Production 56K Personas Dataset

## Overview

**56,560 Indian personas** from **101 cities** across India.

## Distribution

- **Total Personas**: 56,560
- **Cities Covered**: 101
- **Personas per City**: 560

### By City Tier

- **Tier 1** (8 cities): 4,480 personas
  - Mumbai, Delhi, Bangalore, Hyderabad, Ahmedabad, Chennai, Kolkata, Pune

- **Tier 2** (43 cities): 24,080 personas
  - Jaipur, Surat, Lucknow, Kanpur, Nagpur, Indore, and 37 more

- **Tier 3** (50 cities): 28,000 personas
  - Mysore, Noida, Kochi, Dehradun, Udaipur, and 45 more

## Persona Structure

Each persona includes:

- **Identity**: Demographics, location, income, education, employment
- **DNA Traits**: Trust bias, skepticism, price sensitivity, brand loyalty (0-100 scale)
- **Psychology**: Big Five traits, India-specific traits, decision style
- **Behavior**: Commerce habits, device usage, content consumption
- **Market Profile**: Vote weight, belief update rate, confidence style
- **Pains & Goals**: Category interests, pain points, aspirations

## File Format

```json
{
  "persona_id": "IN-PER-000001",
  "identity": {
    "geo": {
      "city": "Mumbai",
      "state": "Maharashtra",
      "city_tier": "tier_1"
    },
    "demographics": { "age": 28, "gender": "male" },
    "income": { "monthly_household_income_inr": 45000 }
  },
  "persona_dna": {
    "dimensions": {
      "trust_bias": 65,
      "skepticism_index": 45,
      "price_sensitivity": 72,
      "brand_loyalty": 58
    }
  },
  "market_profile": {
    "belief_update_rate": 0.617,
    "default_role": "swing"
  }
}
```

## Usage

### Load Personas

```python
from pathlib import Path
import json

persona_dir = Path("vaults/production_56k/personas")
personas = []

for pfile in persona_dir.glob("IN-PER-*.json"):
    with open(pfile) as f:
        personas.append(json.load(f))

print(f"Loaded {len(personas)} personas")
```

### Filter by City Tier

```python
# Get only Tier 1 personas
tier1 = [p for p in personas if p["identity"]["geo"]["city_tier"] == "tier_1"]

# Get specific city
mumbai = [p for p in personas if p["identity"]["geo"]["city"] == "Mumbai"]
```

### Query by DNA Traits

```python
# Highly price-sensitive personas (>80)
price_sensitive = [
    p for p in personas
    if p["persona_dna"]["dimensions"]["price_sensitivity"] > 80
]

# Low trust, high skepticism
skeptical = [
    p for p in personas
    if p["persona_dna"]["dimensions"]["trust_bias"] < 40
    and p["persona_dna"]["dimensions"]["skepticism_index"] > 70
]
```

## Generation Details

- **Generated**: 2026-01-26
- **Generator**: `generate_56k_personas.py`
- **Schema Version**: 0.1
- **Quality Score**: 0.65-0.98 per persona

## File Size

- **Total Size**: ~442 MB
- **Per Persona**: ~8 KB average
- **Format**: JSON with 2-space indentation

## Use Cases

1. **Market Simulations**: Run Bayesian predictions with large sample sizes
2. **Segmentation Analysis**: Compare adoption across cities, tiers, demographics
3. **A/B Testing**: Create control vs treatment groups
4. **Persona Sampling**: Select representative subsets for quick tests
5. **Geographic Analysis**: Compare behavior across regions

## Quality Assurance

✅ All personas have complete fields
✅ DNA traits randomized within realistic ranges
✅ Income scaled by city tier
✅ Age distribution: 18-65 years
✅ Gender balanced across dataset
✅ No duplicate persona IDs

## Next Steps

To use in simulations:

```bash
python3 scripts/market_runner_v3.py \
    --product "Your product description" \
    --personas-dir vaults/production_56k/personas \
    --personas 1000 \
    --rounds 5
```

---

**Dataset ID**: production_56k
**Version**: 1.0
**Status**: Production Ready ✅
