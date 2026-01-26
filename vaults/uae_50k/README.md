# UAE 50K Personas Dataset

## Overview

**50,000 UAE personas** from **10 cities** across the United Arab Emirates.

## Distribution

- **Total Personas**: 50,000
- **Cities Covered**: 10
- **Weighted by Population**

### By City/Emirate

- **Dubai** (Tier 1): 15,000 personas
- **Abu Dhabi** (Tier 1): 12,000 personas
- **Sharjah** (Tier 2): 8,000 personas
- **Ajman** (Tier 2): 4,000 personas
- **Ras Al Khaimah** (Tier 2): 3,000 personas
- **Al Ain** (Tier 2): 3,000 personas
- **Fujairah** (Tier 2): 2,000 personas
- **Umm Al Quwain** (Tier 2): 1,000 personas
- **Kalba** (Tier 3): 1,000 personas
- **Khor Fakkan** (Tier 3): 1,000 personas

### Nationality Distribution

UAE's unique expat-majority demographic (90% expats, 10% locals):

- **Emirati**: ~5,000 (10%)
- **Indian**: ~15,000 (30%)
- **Pakistani**: ~7,500 (15%)
- **Bangladeshi**: ~5,000 (10%)
- **Filipino**: ~5,000 (10%)
- **Egyptian**: ~2,500 (5%)
- **British**: ~2,500 (5%)
- **American**: ~1,500 (3%)
- **Lebanese**: ~1,500 (3%)
- **Iranian**: ~1,500 (3%)
- **Other**: ~3,000 (6%)

## Persona Structure

Each persona includes:

- **Identity**: Demographics, location, income in AED, nationality, education, employment
- **DNA Traits**: Trust bias, skepticism, price sensitivity, brand loyalty, status drive (0-100 scale)
- **Psychology**: Big Five traits, UAE-specific traits (luxury affinity, convenience priority, tech adoption), decision style
- **Behavior**: Commerce habits (Noon, Amazon.ae, Namshi), device usage (high 5G/iOS adoption), content consumption
- **Market Profile**: Vote weight, belief update rate, confidence style
- **Pains & Goals**: Category interests, pain points specific to UAE market

## File Format

```json
{
  "persona_id": "AE-PER-000001",
  "identity": {
    "geo": {
      "country": "UAE",
      "emirate": "Dubai",
      "city": "Dubai",
      "city_tier": "tier_1"
    },
    "demographics": {
      "age": 32,
      "gender": "male",
      "nationality": "Indian"
    },
    "income": {
      "monthly_income_aed": 8000,
      "monthly_income_inr_equivalent": 184000
    }
  },
  "persona_dna": {
    "dimensions": {
      "trust_bias": 72,
      "skepticism_index": 35,
      "price_sensitivity": 65,
      "brand_loyalty": 68,
      "status_drive": 75,
      "convenience_drive": 88
    }
  },
  "psychology": {
    "uae_specific_traits": {
      "trust_in_brands": 78,
      "luxury_affinity": 65,
      "convenience_priority": 85,
      "tech_adoption": 82,
      "online_shopping_comfort": 88
    }
  },
  "behavior": {
    "commerce": {
      "preferred_marketplaces": ["Noon", "Amazon.ae", "Namshi", "Carrefour", "Talabat"],
      "online_purchase_frequency": "weekly"
    },
    "devices": {
      "phone_os": "ios",
      "network": "5g",
      "data_pack_unlimited": true
    }
  }
}
```

## UAE Market Characteristics

### Income Ranges (AED/month)

**Emiratis**:
- Tier 1 cities: 15,000-50,000 AED
- Tier 2 cities: 12,000-28,000 AED

**Western Expats** (British, American, Lebanese):
- Tier 1 cities: 12,000-35,000 AED
- Tier 2 cities: 10,000-18,000 AED

**Asian Expats** (Indian, Pakistani, Filipino, Bangladeshi):
- Tier 1 cities: 3,000-12,000 AED
- Tier 2 cities: 2,500-6,000 AED

**Exchange Rate**: 1 AED ≈ ₹23

### Key Traits vs Indian Market

Compared to India, UAE personas have:
- **Higher trust** (30-85 vs 25-75 in India)
- **Lower skepticism** (20-70 vs 30-85 in India)
- **Higher convenience drive** (60-98 vs 50-90 in India)
- **Higher status consciousness** (40-90 vs 35-80 in India)
- **Higher tech adoption** (60-95 vs 40-85 in India)
- **Lower patience for friction** (30-65 vs 35-75 in India)

### Language Distribution

- **Arabic**: Emiratis, Egyptians, Lebanese
- **English**: Primary business language, used by most expats
- **Hindi/Urdu**: Indian and Pakistani expats
- **Tagalog**: Filipino expats
- **Bengali**: Bangladeshi expats
- **Farsi**: Iranian expats

Most personas have English as primary or secondary language.

## Usage

### Load UAE Personas

```python
from pathlib import Path
import json

persona_dir = Path("vaults/uae_50k/personas")
personas = []

for pfile in persona_dir.glob("AE-PER-*.json"):
    with open(pfile) as f:
        personas.append(json.load(f))

print(f"Loaded {len(personas)} UAE personas")
```

### Filter by Emirate

```python
# Dubai personas only
dubai = [p for p in personas if p["identity"]["geo"]["city"] == "Dubai"]

# Abu Dhabi emirate (includes Al Ain)
abu_dhabi = [p for p in personas if p["identity"]["geo"]["emirate"] == "Abu Dhabi"]
```

### Filter by Nationality

```python
# Emirati nationals only
emiratis = [p for p in personas if p["identity"]["demographics"]["nationality"] == "Emirati"]

# Indian expats
indian_expats = [p for p in personas if p["identity"]["demographics"]["nationality"] == "Indian"]

# Western expats
western = [p for p in personas
           if p["identity"]["demographics"]["nationality"] in ["British", "American"]]
```

### Query by Income

```python
# High earners (>20,000 AED/month)
high_earners = [
    p for p in personas
    if p["identity"]["income"]["monthly_income_aed"] > 20000
]

# Budget-conscious expats (<5,000 AED/month)
budget_conscious = [
    p for p in personas
    if p["identity"]["income"]["monthly_income_aed"] < 5000
]
```

### Run Market Simulation

```python
from src.simulator.market_simulator_v3_calibrated import MarketSimulatorV3

sim = MarketSimulatorV3("vaults/uae_50k/personas")

# Test luxury product
result = sim.run(
    product="Premium luxury perfume AED 500, sold at Dubai Mall",
    max_personas=1000,
    rounds=5
)

print(f"Adoption: {result['result']['adoption_probability']:.1%}")
print(f"Divergence: {result['result']['divergence']:.4f}")
```

## Generation Details

- **Generated**: 2026-01-26
- **Generator**: `generate_50k_uae_personas.py`
- **Schema Version**: 0.1
- **Quality Score**: 0.70-0.95 per persona
- **Persona ID Format**: AE-PER-XXXXXX (000001 to 050000)

## File Size

- **Total Size**: ~391 MB
- **Per Persona**: ~8 KB average
- **Format**: JSON with 2-space indentation

## Use Cases

1. **UAE Market Entry**: Predict product adoption in Dubai, Abu Dhabi, Sharjah
2. **Expat Segmentation**: Compare behavior by nationality (Emirati vs Indian vs Western)
3. **Luxury vs Budget**: Test products across income segments
4. **Multi-Language Strategy**: Understand language preferences
5. **Geographic Targeting**: Compare Tier 1 (Dubai, Abu Dhabi) vs Tier 2/3 cities
6. **Cross-Market Comparison**: Compare UAE adoption vs India (56K dataset)

## Market Insights

### High-Performing Categories in UAE

- **Electronics & Tech**: 50-95% interest (vs 40-85% in India)
- **Travel**: 60-98% interest (vs 50-85% in India)
- **Luxury**: 30-85% interest (vs 20-70% in India)
- **Food Delivery**: 50-95% interest (very high convenience drive)
- **Fashion**: 40-90% interest (high status consciousness)

### Popular Platforms

- **E-commerce**: Noon, Amazon.ae, Namshi, Carrefour
- **Food Delivery**: Talabat, Deliveroo, Instashop, Zomato
- **Social**: Instagram, WhatsApp, TikTok, Snapchat (younger), LinkedIn (professionals)

### Payment Behavior

- Higher card usage (vs cash in India)
- Comfortable with digital wallets
- Premium credit card ownership common among high earners
- Buy Now Pay Later (BNPL) popular among younger expats

## Quality Assurance

✅ All 50,000 personas have complete fields
✅ DNA traits randomized within UAE-realistic ranges
✅ Income scaled by nationality and city tier
✅ Age distribution: 22-55 years (working age expat population)
✅ Nationality distribution matches UAE demographics (90% expats)
✅ No duplicate persona IDs
✅ Multi-language support (9 languages)
✅ UAE-specific traits (luxury affinity, convenience priority, tech adoption)

## Next Steps

### Test with Market Simulator

```bash
python3 src/simulator/market_simulator_v3_calibrated.py \
    --vault vaults/uae_50k/personas \
    --product "Premium skincare AED 299, available on Noon" \
    --personas 1000
```

### Compare with Indian Market

```python
# Load both markets
india_sim = MarketSimulatorV3("vaults/production_56k/personas")
uae_sim = MarketSimulatorV3("vaults/uae_50k/personas")

# Same product in both markets
product = "Premium facewash ₹699 / AED 99"

india_result = india_sim.run(product, max_personas=1000)
uae_result = uae_sim.run(product, max_personas=1000)

print(f"India adoption: {india_result['result']['adoption_probability']:.1%}")
print(f"UAE adoption: {uae_result['result']['adoption_probability']:.1%}")
```

---

**Dataset ID**: uae_50k
**Version**: 1.0
**Status**: Production Ready ✅
**Market**: United Arab Emirates (Dubai, Abu Dhabi, Sharjah + 7 more cities)
**Next Expansion**: African markets (Nigeria, Kenya, South Africa, Egypt)
