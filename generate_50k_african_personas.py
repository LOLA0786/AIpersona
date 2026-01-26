#!/usr/bin/env python3
"""
Generate 50,000 African personas from major markets
Covers Nigeria, Kenya, South Africa, and Egypt
"""

import json
import random
from pathlib import Path
from datetime import datetime

print("\n" + "="*80)
print("GENERATING 50,000 AFRICAN PERSONAS")
print("="*80 + "\n")

# Major African Markets
AFRICAN_CITIES = [
    # NIGERIA (220M people, largest economy)
    {"name": "Lagos", "country": "Nigeria", "tier": "tier_1", "population_weight": 10},
    {"name": "Abuja", "country": "Nigeria", "tier": "tier_1", "population_weight": 6},
    {"name": "Kano", "country": "Nigeria", "tier": "tier_2", "population_weight": 3},
    {"name": "Ibadan", "country": "Nigeria", "tier": "tier_2", "population_weight": 3},
    {"name": "Port Harcourt", "country": "Nigeria", "tier": "tier_2", "population_weight": 2},

    # KENYA (55M people, fintech hub)
    {"name": "Nairobi", "country": "Kenya", "tier": "tier_1", "population_weight": 8},
    {"name": "Mombasa", "country": "Kenya", "tier": "tier_2", "population_weight": 3},
    {"name": "Kisumu", "country": "Kenya", "tier": "tier_2", "population_weight": 2},

    # SOUTH AFRICA (60M people, most developed)
    {"name": "Johannesburg", "country": "South Africa", "tier": "tier_1", "population_weight": 7},
    {"name": "Cape Town", "country": "South Africa", "tier": "tier_1", "population_weight": 6},
    {"name": "Durban", "country": "South Africa", "tier": "tier_2", "population_weight": 3},
    {"name": "Pretoria", "country": "South Africa", "tier": "tier_2", "population_weight": 2},

    # EGYPT (110M people, fastest-growing digital economy)
    {"name": "Cairo", "country": "Egypt", "tier": "tier_1", "population_weight": 9},
    {"name": "Alexandria", "country": "Egypt", "tier": "tier_2", "population_weight": 4},
    {"name": "Giza", "country": "Egypt", "tier": "tier_2", "population_weight": 3},
]

# Currency info
CURRENCY_TO_USD = {
    "Nigeria": {"currency": "NGN", "rate": 0.0013},  # 1 NGN ≈ $0.0013 (≈ ₹770 per USD)
    "Kenya": {"currency": "KES", "rate": 0.0078},    # 1 KES ≈ $0.0078 (≈ ₹128 per USD)
    "South Africa": {"currency": "ZAR", "rate": 0.055},  # 1 ZAR ≈ $0.055 (≈ ₹18 per USD)
    "Egypt": {"currency": "EGP", "rate": 0.032},     # 1 EGP ≈ $0.032 (≈ ₹31 per USD)
}

def get_income_for_city(city):
    """Monthly income in local currency"""
    country = city["country"]
    tier = city["tier"]

    if country == "Nigeria":
        # Income in NGN (Naira)
        if tier == "tier_1":
            return random.choice([50000, 80000, 120000, 180000, 250000, 350000, 500000])
        else:
            return random.choice([40000, 60000, 90000, 130000, 180000])

    elif country == "Kenya":
        # Income in KES (Shillings)
        if tier == "tier_1":
            return random.choice([40000, 60000, 80000, 120000, 180000, 250000])
        else:
            return random.choice([30000, 45000, 65000, 90000, 120000])

    elif country == "South Africa":
        # Income in ZAR (Rand)
        if tier == "tier_1":
            return random.choice([8000, 12000, 18000, 25000, 35000, 50000])
        else:
            return random.choice([6000, 9000, 13000, 18000, 25000])

    elif country == "Egypt":
        # Income in EGP (Pounds)
        if tier == "tier_1":
            return random.choice([5000, 8000, 12000, 18000, 25000, 35000])
        else:
            return random.choice([4000, 6000, 9000, 13000, 18000])

    return 50000

def get_language_for_country(country):
    """Primary language based on country"""
    lang_map = {
        "Nigeria": random.choice(["en", "yo", "ig", "ha"]),  # English, Yoruba, Igbo, Hausa
        "Kenya": random.choice(["en", "sw"]),  # English, Swahili
        "South Africa": random.choice(["en", "zu", "xh", "af"]),  # English, Zulu, Xhosa, Afrikaans
        "Egypt": random.choice(["ar", "ar"]),  # Arabic (majority)
    }
    return lang_map.get(country, "en")

def generate_persona(persona_num, city):
    """Generate a single African persona"""

    country = city["country"]
    currency_info = CURRENCY_TO_USD[country]

    persona_id = f"AF-{country[:2].upper()}-{persona_num:06d}"

    # Demographics
    age = random.choice([20, 22, 25, 28, 30, 33, 35, 38, 40, 42, 45, 48, 50])
    gender = random.choice(["male", "female"])

    # Income in local currency
    income_local = get_income_for_city(city)
    income_usd = int(income_local * currency_info["rate"])
    income_inr = int(income_usd * 83)  # 1 USD ≈ ₹83

    # Language
    primary_lang = get_language_for_country(country)

    # DNA traits (African market characteristics)
    dna = {
        "trust_bias": random.randint(35, 75),  # Moderate trust, cautious of scams
        "skepticism_index": random.randint(40, 80),  # Higher skepticism due to fraud concerns
        "price_sensitivity": random.randint(60, 95),  # Very high price sensitivity
        "status_drive": random.randint(50, 90),  # Strong status consciousness
        "convenience_drive": random.randint(50, 85),  # High but limited by infrastructure
        "brand_loyalty": random.randint(30, 70),  # Moderate, will switch for better deals
        "ad_susceptibility": random.randint(35, 75),
        "switching_likelihood": random.randint(45, 85),  # High if better value
    }

    # Psychology
    psychology = {
        "big_five": {
            "openness": random.randint(45, 85),
            "conscientiousness": random.randint(40, 80),
            "extraversion": random.randint(50, 90),  # Generally high
            "agreeableness": random.randint(45, 85),
            "neuroticism": random.randint(30, 70),
        },
        "african_specific_traits": {
            "mobile_first_mentality": random.randint(70, 98),  # Very high
            "cash_preference": random.randint(40, 85),  # Still significant
            "community_trust": random.randint(60, 95),  # Strong community bonds
            "entrepreneurial_spirit": random.randint(55, 90),
            "social_media_engagement": random.randint(60, 95),
            "financial_inclusion_awareness": random.randint(40, 85),
        },
        "decision_style": {
            "impulsiveness": random.randint(30, 70),
            "risk_tolerance": random.randint(35, 75),
            "need_for_social_proof": random.randint(55, 90),  # Strong
            "patience_for_friction": random.randint(40, 75),
        },
    }

    # Market profile
    market_profile = {
        "default_role": random.choice(["skeptic", "skeptic", "swing", "swing", "early_adopter"]),
        "vote_weight": 1.0,
        "confidence_style": random.choice(["moderate", "moderate", "low"]),
        "susceptible_to_debate": random.randint(40, 75),
        "belief_update_rate": round(random.uniform(0.45, 0.80), 3),
        "voting_rules": {
            "min_confidence_to_vote": 0.30,
            "max_confidence": 0.90,
        },
    }

    # Country-specific platforms
    platforms_by_country = {
        "Nigeria": ["WhatsApp", "Facebook", "Instagram", "Twitter", "TikTok", "Jumia"],
        "Kenya": ["WhatsApp", "Facebook", "Instagram", "Twitter", "M-Pesa", "Jumia"],
        "South Africa": ["WhatsApp", "Facebook", "Instagram", "Twitter", "TikTok", "Takealot"],
        "Egypt": ["WhatsApp", "Facebook", "Instagram", "Twitter", "TikTok"],
    }

    return {
        "schema_version": "0.1",
        "persona_id": persona_id,
        "agent_id": f"agent_persona_{persona_id}",
        "created_at": datetime.utcnow().isoformat() + "Z",
        "updated_at": datetime.utcnow().isoformat() + "Z",
        "status": {
            "active": True,
            "frozen_traits": True,
            "last_used_at": None,
        },
        "identity": {
            "demographics": {
                "age": age,
                "gender": gender,
                "marital_status": random.choice(["single", "single", "married", "married"]),
                "children_count": random.choice([0, 1, 2, 2, 3, 3, 4]),
            },
            "geo": {
                "country": country,
                "city": city["name"],
                "city_tier": city["tier"],
                "locality_type": "urban",
            },
            "language": {
                "primary": primary_lang,
                "secondary": ["en"] if primary_lang != "en" else [],
                "written_style": random.choice(["english", "native", "code_switching"]),
            },
            "education": {
                "highest_level": random.choice([
                    "secondary", "secondary", "diploma", "bachelor", "bachelor", "master"
                ]),
                "field": random.choice([
                    "technology", "business", "engineering", "education",
                    "healthcare", "agriculture", "other"
                ]),
            },
            "employment": {
                "occupation": random.choice([
                    "Software Developer", "Entrepreneur", "Teacher", "Sales",
                    "Banking", "Healthcare Worker", "Government Employee",
                    "Trader", "Driver", "Freelancer", "Student"
                ]),
                "industry": random.choice([
                    "technology", "finance", "retail", "education",
                    "healthcare", "agriculture", "government", "informal"
                ]),
                "job_stability": random.choice(["low", "medium", "medium", "high"]),
                "work_mode": random.choice(["office", "field", "hybrid", "self_employed"]),
            },
            "income": {
                "monthly_income_local": income_local,
                "currency": currency_info["currency"],
                "monthly_income_usd": income_usd,
                "monthly_income_inr_equivalent": income_inr,
            },
            "household": {
                "household_type": random.choice(["nuclear", "nuclear", "extended", "extended"]),
                "dependents_count": random.choice([1, 2, 3, 3, 4, 5]),
                "decision_maker": random.choice(["self", "spouse", "family_consensus", "family_consensus"]),
                "financial_responsibility": random.choice(["high", "high", "medium"]),
            },
        },
        "psychology": psychology,
        "behavior": {
            "commerce": {
                "online_purchase_frequency": random.choice(["rarely", "monthly", "monthly", "weekly"]),
                "preferred_platforms": random.sample(
                    platforms_by_country[country],
                    k=min(random.randint(3, 5), len(platforms_by_country[country]))
                ),
                "payment_preference": random.choice([
                    "mobile_money", "mobile_money", "cash", "cash", "card", "bank_transfer"
                ]),
                "returns_behavior": random.choice(["rarely", "rarely", "sometimes"]),
                "brand_loyalty": dna["brand_loyalty"],
                "price_sensitivity": dna["price_sensitivity"],
            },
            "devices": {
                "phone_os": random.choice(["android", "android", "android", "ios"]),
                "phone_tier": random.choice(["entry", "entry", "midrange", "midrange", "premium"]),
                "network": random.choice(["3g", "4g", "4g", "4g"]),
                "data_pack_size": random.choice(["500MB", "1GB", "2GB", "5GB", "unlimited"]),
            },
            "content": {
                "primary_platforms": random.sample(
                    platforms_by_country[country],
                    k=min(random.randint(3, 5), len(platforms_by_country[country]))
                ),
                "daily_usage_hours": random.choice([2, 3, 4, 5, 6]),
                "ad_tolerance": random.randint(40, 80),
                "influencer_susceptibility": random.randint(50, 90),
            },
        },
        "pains_and_goals": {
            "top_pains": random.sample([
                "High shipping costs",
                "Payment method limitations",
                "Delivery reliability concerns",
                "Product authenticity worries",
                "Internet connectivity issues",
                "Limited local payment options",
                "Trust in online sellers",
                "Currency fluctuation risks",
            ], k=random.randint(3, 4)),
            "top_goals": random.sample([
                "Financial stability",
                "Business/side hustle success",
                "Education for children",
                "Property ownership",
                "Better healthcare access",
                "Travel opportunities",
                "Digital skills development",
            ], k=random.randint(2, 3)),
            "category_interest": {
                "fintech": random.randint(60, 95),  # Very high in Africa
                "electronics": random.randint(50, 85),
                "fashion": random.randint(45, 85),
                "beauty": random.randint(40, 80),
                "food": random.randint(50, 90),
                "health": random.randint(55, 90),
                "education": random.randint(60, 95),  # Very high priority
                "agriculture": random.randint(40, 80),
                "mobile_data": random.randint(70, 98),  # Critical
                "entertainment": random.randint(50, 85),
            },
        },
        "voice": {
            "tone": random.choice(["friendly", "casual", "enthusiastic"]),
            "register": random.choice(["english", "native", "code_switching"]),
            "emoji_frequency": random.choice(["medium", "high", "high"]),
            "writing_quirks": {
                "uses_short_sentences": random.choice([True, False]),
                "uses_local_slang": random.choice([True, True, False]),
                "uses_exclamation_marks": random.choice([True, True, False]),
            },
        },
        "contradictions": [],
        "persona_dna": {
            "dna_version": "0.1",
            "fingerprint": f"dna:{random.randint(100000, 999999):06x}",
            "dimensions": dna,
        },
        "market_profile": market_profile,
        "guardrails": {
            "disallowed_outputs": [
                "hate",
                "explicit_sexual_content",
                "instructions_for_illegal_activity",
            ],
            "content_policy_mode": "safe_african_consumer",
        },
        "debug": {
            "generation": {
                "seed": random.randint(100000, 999999),
                "quality_score": round(random.uniform(0.68, 0.94), 3),
            },
            "tags": [
                city["tier"],
                city["country"].lower().replace(" ", "_"),
                city["name"].lower().replace(" ", "_"),
                "african_market",
                "mobile_first"
            ],
        },
    }

# Calculate distribution
total_weight = sum(c["population_weight"] for c in AFRICAN_CITIES)
personas_per_weight = 50000 / total_weight

output_dir = Path("vaults/africa_50k/personas")
output_dir.mkdir(parents=True, exist_ok=True)

print(f"Output directory: {output_dir}")
print(f"Total personas: 50,000")
print(f"Countries: 4 (Nigeria, Kenya, South Africa, Egypt)")
print(f"Cities: {len(AFRICAN_CITIES)}\n")

persona_count = 1

for city in AFRICAN_CITIES:
    personas_for_city = int(city["population_weight"] * personas_per_weight)
    print(f"Generating {personas_for_city} personas for {city['name']}, {city['country']} ({city['tier']})...")

    for i in range(personas_for_city):
        persona = generate_persona(persona_count, city)

        filename = output_dir / f"{persona['persona_id']}.json"
        with open(filename, "w") as f:
            json.dump(persona, f, indent=2, ensure_ascii=False)

        persona_count += 1

print(f"\n✅ Generated {persona_count - 1} personas!")
print(f"✅ Saved to: {output_dir}")

# Summary
print("\n" + "="*80)
print("SUMMARY - AFRICAN MARKET PERSONAS")
print("="*80 + "\n")

print(f"Total personas: {persona_count - 1:,}")
print(f"Cities covered: {len(AFRICAN_CITIES)}")
print(f"\nBy Country:")

country_counts = {}
for city in AFRICAN_CITIES:
    count = int(city["population_weight"] * personas_per_weight)
    country = city["country"]
    country_counts[country] = country_counts.get(country, 0) + count

for country, count in sorted(country_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  {country}: {count:,} personas")

print(f"\nTop Cities:")
for city in sorted(AFRICAN_CITIES, key=lambda x: x["population_weight"], reverse=True)[:8]:
    count = int(city["population_weight"] * personas_per_weight)
    print(f"  {city['name']}, {city['country']}: {count:,} personas")

print(f"\nMarket Characteristics:")
print(f"  Mobile-first: 70-98% score (vs 60-90% in UAE)")
print(f"  Price sensitivity: 60-95% (vs 20-80% in UAE)")
print(f"  Fintech interest: 60-95% (highest globally)")
print(f"  Community trust: 60-95% (strong social bonds)")
print(f"  Entrepreneurial spirit: 55-90%")

print("\n✅ AFRICAN MARKET EXPANSION COMPLETE!")
print("✅ Total Markets: India (56K) + UAE (50K) + Africa (50K) = 156K personas")
print("✅ Ready for pan-global market simulations!")
print()
