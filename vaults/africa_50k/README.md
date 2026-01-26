# Africa 50K Personas Dataset

## Overview

**49,992 African personas** from **15 cities** across **4 major African markets**.

## Distribution

- **Total Personas**: 49,992
- **Countries Covered**: 4 (Nigeria, Kenya, South Africa, Egypt)
- **Cities Covered**: 15
- **Weighted by Economic Significance**

### By Country

- **Nigeria**: 16,899 personas (34%)
  - Africa's largest economy (220M people)
  - Major cities: Lagos, Abuja, Kano, Ibadan, Port Harcourt

- **South Africa**: 12,674 personas (25%)
  - Most developed African economy (60M people)
  - Major cities: Johannesburg, Cape Town, Durban, Pretoria

- **Egypt**: 11,266 personas (23%)
  - Fastest-growing digital economy in North Africa (110M people)
  - Major cities: Cairo, Alexandria, Giza

- **Kenya**: 9,153 personas (18%)
  - Fintech and M-Pesa hub (55M people)
  - Major cities: Nairobi, Mombasa, Kisumu

### Top Cities by Persona Count

1. **Lagos, Nigeria**: 7,042 personas (tier_1)
2. **Cairo, Egypt**: 6,338 personas (tier_1)
3. **Nairobi, Kenya**: 5,633 personas (tier_1)
4. **Johannesburg, South Africa**: 4,929 personas (tier_1)
5. **Cape Town, South Africa**: 4,225 personas (tier_1)
6. **Abuja, Nigeria**: 4,225 personas (tier_1)
7. **Alexandria, Egypt**: 2,816 personas (tier_2)
8. **Durban, South Africa**: 2,112 personas (tier_2)

## Persona Structure

Each persona includes:

- **Identity**: Demographics, location, income in local currency (NGN/KES/ZAR/EGP), education, employment
- **DNA Traits**: Trust bias, skepticism, price sensitivity (60-95%, highest globally), brand loyalty (0-100 scale)
- **Psychology**: Big Five traits, African-specific traits (mobile-first mentality, community trust, entrepreneurial spirit), decision style
- **Behavior**: Commerce habits, payment preferences (mobile money, cash, cards), device usage (Android-heavy), content consumption
- **Market Profile**: Vote weight, belief update rate, confidence style (more skeptical than UAE/India)
- **Pains & Goals**: Category interests, pain points specific to African markets

## File Format

```json
{
  "persona_id": "AF-NI-000001",
  "identity": {
    "geo": {
      "country": "Nigeria",
      "city": "Lagos",
      "city_tier": "tier_1"
    },
    "demographics": {
      "age": 28,
      "gender": "male"
    },
    "income": {
      "monthly_income_local": 120000,
      "currency": "NGN",
      "monthly_income_usd": 156,
      "monthly_income_inr_equivalent": 12948
    }
  },
  "persona_dna": {
    "dimensions": {
      "trust_bias": 52,
      "skepticism_index": 68,
      "price_sensitivity": 82,
      "brand_loyalty": 48,
      "status_drive": 75,
      "convenience_drive": 72
    }
  },
  "psychology": {
    "african_specific_traits": {
      "mobile_first_mentality": 88,
      "cash_preference": 65,
      "community_trust": 82,
      "entrepreneurial_spirit": 78,
      "social_media_engagement": 85,
      "financial_inclusion_awareness": 72
    }
  },
  "behavior": {
    "commerce": {
      "payment_preference": "mobile_money",
      "online_purchase_frequency": "monthly",
      "preferred_platforms": ["WhatsApp", "Jumia", "Facebook"]
    },
    "devices": {
      "phone_os": "android",
      "network": "4g",
      "data_pack_size": "2GB"
    }
  }
}
```

## Currency Exchange Rates (Approximate)

| Country | Currency | To USD | To INR |
|---------|----------|--------|--------|
| Nigeria | NGN (Naira) | 0.0013 | 0.11 |
| Kenya | KES (Shillings) | 0.0078 | 0.65 |
| South Africa | ZAR (Rand) | 0.055 | 4.56 |
| Egypt | EGP (Pounds) | 0.032 | 2.66 |

### Income Ranges (Monthly)

**Nigeria (NGN)**:
- Tier 1 cities: 50,000 - 500,000 NGN ($65 - $650)
- Tier 2 cities: 40,000 - 180,000 NGN ($52 - $234)

**Kenya (KES)**:
- Tier 1 cities: 40,000 - 250,000 KES ($312 - $1,950)
- Tier 2 cities: 30,000 - 120,000 KES ($234 - $936)

**South Africa (ZAR)**:
- Tier 1 cities: 8,000 - 50,000 ZAR ($440 - $2,750)
- Tier 2 cities: 6,000 - 25,000 ZAR ($330 - $1,375)

**Egypt (EGP)**:
- Tier 1 cities: 5,000 - 35,000 EGP ($160 - $1,120)
- Tier 2 cities: 4,000 - 18,000 EGP ($128 - $576)

## Usage

### Load African Personas

```python
from pathlib import Path
import json

persona_dir = Path("vaults/africa_50k/personas")
personas = []

for pfile in persona_dir.glob("AF-*.json"):
    with open(pfile) as f:
        personas.append(json.load(f))

print(f"Loaded {len(personas)} African personas")
```

### Filter by Country

```python
# Nigeria personas
nigeria = [p for p in personas if p["identity"]["geo"]["country"] == "Nigeria"]

# South Africa personas
south_africa = [p for p in personas if p["identity"]["geo"]["country"] == "South Africa"]

# Kenya fintech-savvy personas
kenya_fintech = [
    p for p in personas
    if p["identity"]["geo"]["country"] == "Kenya"
    and p["pains_and_goals"]["category_interest"]["fintech"] > 80
]
```

### Filter by Payment Preference

```python
# Mobile money users (primary in Africa)
mobile_money = [
    p for p in personas
    if p["behavior"]["commerce"]["payment_preference"] == "mobile_money"
]

# Cash-only users
cash_only = [
    p for p in personas
    if p["behavior"]["commerce"]["payment_preference"] == "cash"
]
```

### Query by Income Level

```python
# High earners (>$500/month USD equivalent)
high_earners = [
    p for p in personas
    if p["identity"]["income"]["monthly_income_usd"] > 500
]

# Budget-conscious (<$200/month)
budget_conscious = [
    p for p in personas
    if p["identity"]["income"]["monthly_income_usd"] < 200
]
```

### Run Market Simulation

```python
from src.simulator.market_simulator_v3_calibrated import MarketSimulatorV3

sim = MarketSimulatorV3("vaults/africa_50k/personas")

# Test mobile money product
result = sim.run(
    product="Mobile money transfer app, 2% fee, instant transfers",
    max_personas=1000,
    rounds=5
)

print(f"Adoption: {result['result']['adoption_probability']:.1%}")
print(f"Divergence: {result['result']['divergence']:.4f}")
```

## Generation Details

- **Generated**: 2026-01-26
- **Generator**: `generate_50k_african_personas.py`
- **Schema Version**: 0.1
- **Quality Score**: 0.68-0.94 per persona
- **Persona ID Format**: AF-{Country_Code}-XXXXXX (e.g., AF-NI-000001, AF-KE-000001)

## File Size

- **Total Size**: ~391 MB
- **Per Persona**: ~8 KB average
- **Format**: JSON with 2-space indentation

## Use Cases

1. **African Market Entry**: Predict product adoption in Lagos, Nairobi, Johannesburg, Cairo
2. **Fintech Products**: Test mobile money, digital wallets, microloans, savings products
3. **Mobile-First Strategy**: Validate app-based products (very high mobile adoption)
4. **Payment Method Design**: Understand cash vs mobile money vs card preferences
5. **Price Point Optimization**: Test across different income levels and currencies
6. **Cross-Market Comparison**: Compare Africa vs India vs UAE adoption patterns
7. **Language Strategy**: Test English vs local language content

## African Market Characteristics

### Key Differentiators vs UAE/India

**Compared to UAE:**
- Much higher price sensitivity (60-95% vs 20-80%)
- Higher mobile-first mentality (70-98% vs 60-95%)
- Lower trust bias (35-75% vs 30-85%)
- Higher skepticism (40-80% vs 20-70%)
- Stronger community bonds (60-95% vs varies)

**Compared to India:**
- Higher mobile-first mentality (70-98% vs 55-85%)
- Similar price sensitivity (60-95% vs 50-95%)
- Higher entrepreneurial spirit (55-90% vs 40-75%)
- Higher fintech interest (60-95% vs 50-85%)

### Top Performing Categories

- **Fintech/Mobile Money**: 60-95% interest (highest globally)
- **Education**: 60-95% interest (major priority)
- **Mobile Data**: 70-98% interest (critical utility)
- **Health**: 55-90% interest
- **Food**: 50-90% interest

### Popular Platforms by Country

**Nigeria:**
- E-commerce: Jumia
- Social: WhatsApp, Facebook, Instagram, Twitter, TikTok
- Payment: Cash, mobile money, bank transfer

**Kenya:**
- Payment: M-Pesa (dominant), Airtel Money
- E-commerce: Jumia, Kilimall
- Social: WhatsApp, Facebook, Instagram

**South Africa:**
- E-commerce: Takealot, Superbalist
- Social: WhatsApp, Facebook, Instagram, Twitter
- Payment: Cards (higher adoption), SnapScan, Zapper

**Egypt:**
- Social: WhatsApp, Facebook, Instagram, TikTok
- Payment: Cash (still dominant), Fawry, mobile wallets
- Growing digital banking adoption

### Payment Behavior

- **Mobile Money**: Dominant in Kenya, growing in Nigeria
- **Cash**: Still significant across all markets (40-85% preference)
- **Cards**: Higher in South Africa, lower elsewhere
- **Bank Transfer**: Growing adoption in urban areas
- **Agent Banking**: Popular in rural/underbanked areas

### Device & Connectivity

- **Android Dominance**: 75%+ Android vs iOS
- **Entry/Midrange Devices**: Budget devices most common
- **3G/4G Mix**: 4G growing but 3G still prevalent
- **Data Constraints**: Limited data packs (500MB-5GB), not unlimited
- **Wi-Fi Access**: Limited outside major cities

## Quality Assurance

✅ All 49,992 personas have complete fields
✅ DNA traits randomized within African-realistic ranges
✅ Income scaled by country and city tier
✅ Age distribution: 20-50 years (working age population)
✅ No duplicate persona IDs
✅ Multi-language support (English, Yoruba, Igbo, Hausa, Swahili, Zulu, Xhosa, Afrikaans, Arabic)
✅ African-specific traits (mobile-first, community trust, entrepreneurial spirit)
✅ Payment preferences reflect real market behavior (mobile money, cash, cards)

## Market Insights

### Nigeria (34% of dataset)
- Largest economy in Africa
- High entrepreneurial activity
- Growing e-commerce adoption (Jumia)
- Cash still dominant but mobile money growing
- Strong social media engagement

### Kenya (18% of dataset)
- M-Pesa birthplace, highest mobile money adoption globally
- Fintech hub of Africa
- High smartphone penetration in urban areas
- Strong peer-to-peer payment culture
- WhatsApp commerce popular

### South Africa (25% of dataset)
- Most developed market infrastructure
- Higher card payment adoption
- Strong e-commerce ecosystem (Takealot)
- Higher average incomes
- More premium device ownership

### Egypt (23% of dataset)
- Largest Arabic-speaking market in Africa
- Fast-growing digital economy
- Young, tech-savvy population
- Mobile wallets (Fawry) gaining traction
- High social media usage

## Next Steps

### Test with Market Simulator

```bash
python3 src/simulator/market_simulator_v3_calibrated.py \
    --vault vaults/africa_50k/personas \
    --product "Mobile money transfer, 1% fee, instant" \
    --personas 1000
```

### Compare Across Markets

```python
# Load all three markets
india_sim = MarketSimulatorV3("vaults/production_56k/personas")
uae_sim = MarketSimulatorV3("vaults/uae_50k/personas")
africa_sim = MarketSimulatorV3("vaults/africa_50k/personas")

# Same product across markets
product = "Premium smartphone $299"

india_result = india_sim.run(product, max_personas=1000)
uae_result = uae_sim.run(product, max_personas=1000)
africa_result = africa_sim.run(product, max_personas=1000)

print(f"India adoption: {india_result['result']['adoption_probability']:.1%}")
print(f"UAE adoption: {uae_result['result']['adoption_probability']:.1%}")
print(f"Africa adoption: {africa_result['result']['adoption_probability']:.1%}")
```

### Fintech Product Testing

```python
# African market is ideal for fintech products
fintech_sim = MarketSimulatorV3("vaults/africa_50k/personas")

products = [
    "Micro-loan $50, 5% interest, 30 days",
    "Mobile savings account, 4% interest, no minimum",
    "Bill payment app, 1% cashback",
    "Instant money transfer, 0.5% fee"
]

for product in products:
    result = fintech_sim.run(product, max_personas=500)
    print(f"{product}: {result['result']['adoption_probability']:.1%}")
```

---

**Dataset ID**: africa_50k
**Version**: 1.0
**Status**: Production Ready ✅
**Markets**: Nigeria, Kenya, South Africa, Egypt
**Total Global Coverage**: India (56K) + UAE (50K) + Africa (50K) = **156,000+ personas**
**Next Expansion**: Latin America (Brazil, Mexico, Argentina) or Southeast Asia (Indonesia, Philippines, Vietnam)
