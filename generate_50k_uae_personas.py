#!/usr/bin/env python3
"""
Generate 50,000 UAE personas from major cities
Covers Dubai, Abu Dhabi, Sharjah, and other Emirates
"""

import json
import random
from pathlib import Path
from datetime import datetime

print("\n" + "="*80)
print("GENERATING 50,000 UAE PERSONAS")
print("="*80 + "\n")

# UAE Cities and Emirates
UAE_CITIES = [
    # Tier 1 (Major hubs)
    {"name": "Dubai", "emirate": "Dubai", "tier": "tier_1", "population_weight": 15},
    {"name": "Abu Dhabi", "emirate": "Abu Dhabi", "tier": "tier_1", "population_weight": 12},

    # Tier 2 (Secondary cities)
    {"name": "Sharjah", "emirate": "Sharjah", "tier": "tier_2", "population_weight": 8},
    {"name": "Ajman", "emirate": "Ajman", "tier": "tier_2", "population_weight": 4},
    {"name": "Ras Al Khaimah", "emirate": "Ras Al Khaimah", "tier": "tier_2", "population_weight": 3},
    {"name": "Fujairah", "emirate": "Fujairah", "tier": "tier_2", "population_weight": 2},
    {"name": "Umm Al Quwain", "emirate": "Umm Al Quwain", "tier": "tier_2", "population_weight": 1},
    {"name": "Al Ain", "emirate": "Abu Dhabi", "tier": "tier_2", "population_weight": 3},
    {"name": "Kalba", "emirate": "Sharjah", "tier": "tier_3", "population_weight": 1},
    {"name": "Khor Fakkan", "emirate": "Sharjah", "tier": "tier_3", "population_weight": 1},
]

# Nationality distribution (UAE is 90% expats)
NATIONALITIES = [
    {"name": "Emirati", "weight": 10},  # 10% locals
    {"name": "Indian", "weight": 30},   # 30% Indian expats
    {"name": "Pakistani", "weight": 15},
    {"name": "Bangladeshi", "weight": 10},
    {"name": "Filipino", "weight": 10},
    {"name": "Egyptian", "weight": 5},
    {"name": "British", "weight": 5},
    {"name": "American", "weight": 3},
    {"name": "Lebanese", "weight": 3},
    {"name": "Iranian", "weight": 3},
    {"name": "Other", "weight": 6},
]

def get_random_nationality():
    """Weighted random nationality"""
    total = sum(n["weight"] for n in NATIONALITIES)
    rand = random.randint(1, total)
    cumulative = 0
    for nat in NATIONALITIES:
        cumulative += nat["weight"]
        if rand <= cumulative:
            return nat["name"]
    return "Other"

def get_language_for_nationality(nationality):
    """Primary language based on nationality"""
    lang_map = {
        "Emirati": "ar",
        "Indian": random.choice(["en", "hi", "ta", "ml"]),
        "Pakistani": random.choice(["ur", "en"]),
        "Bangladeshi": "bn",
        "Filipino": random.choice(["tl", "en"]),
        "Egyptian": "ar",
        "British": "en",
        "American": "en",
        "Lebanese": "ar",
        "Iranian": "fa",
        "Other": "en",
    }
    return lang_map.get(nationality, "en")

def get_income_for_nationality_and_city(nationality, city_tier):
    """Income in AED (1 AED ≈ ₹23)"""
    # Emiratis earn 2-3x more than expats
    # Western expats earn more than Asian expats

    if nationality == "Emirati":
        if city_tier == "tier_1":
            return random.choice([15000, 20000, 25000, 30000, 40000, 50000])
        else:
            return random.choice([12000, 15000, 18000, 22000, 28000])

    elif nationality in ["British", "American", "Lebanese"]:
        if city_tier == "tier_1":
            return random.choice([12000, 15000, 18000, 22000, 28000, 35000])
        else:
            return random.choice([10000, 12000, 15000, 18000])

    elif nationality in ["Indian", "Pakistani", "Filipino", "Bangladeshi", "Egyptian"]:
        if city_tier == "tier_1":
            return random.choice([3000, 4000, 5000, 6500, 8000, 10000, 12000])
        else:
            return random.choice([2500, 3000, 3500, 4500, 6000])

    else:
        return random.choice([4000, 5000, 6000, 8000, 10000])

def generate_persona(persona_num, city, nationality):
    """Generate a single UAE persona"""

    persona_id = f"AE-PER-{persona_num:06d}"

    # Demographics
    age = random.choice([22, 25, 28, 30, 33, 35, 38, 40, 42, 45, 48, 50, 52, 55])
    gender = random.choice(["male", "female"])

    # Income
    income_aed = get_income_for_nationality_and_city(nationality, city["tier"])

    # Language
    primary_lang = get_language_for_nationality(nationality)

    # DNA traits (UAE market has different characteristics)
    dna = {
        "trust_bias": random.randint(30, 85),  # Higher trust in Dubai/UAE
        "skepticism_index": random.randint(20, 70),  # Lower skepticism than India
        "price_sensitivity": random.randint(20, 80) if nationality in ["Indian", "Pakistani", "Bangladeshi", "Filipino"] else random.randint(10, 50),
        "status_drive": random.randint(40, 90),  # High status consciousness
        "convenience_drive": random.randint(60, 98),  # Very high convenience focus
        "brand_loyalty": random.randint(40, 90),  # High brand loyalty
        "ad_susceptibility": random.randint(30, 80),
        "switching_likelihood": random.randint(30, 75),
    }

    # Psychology
    psychology = {
        "big_five": {
            "openness": random.randint(40, 85),
            "conscientiousness": random.randint(45, 88),
            "extraversion": random.randint(35, 80),
            "agreeableness": random.randint(50, 85),
            "neuroticism": random.randint(20, 65),
        },
        "uae_specific_traits": {
            "trust_in_brands": random.randint(50, 85),
            "luxury_affinity": random.randint(30, 90),
            "convenience_priority": random.randint(65, 95),
            "tech_adoption": random.randint(60, 95),
            "online_shopping_comfort": random.randint(60, 95),
            "privacy_concern": random.randint(40, 75),
        },
        "decision_style": {
            "impulsiveness": random.randint(25, 70),
            "risk_tolerance": random.randint(40, 85),
            "need_for_social_proof": random.randint(45, 80),
            "patience_for_friction": random.randint(30, 65),
        },
    }

    # Market profile
    market_profile = {
        "default_role": random.choice(["swing", "swing", "early_adopter", "early_adopter", "skeptic"]),
        "vote_weight": 1.0,
        "confidence_style": random.choice(["moderate", "high", "high"]),
        "susceptible_to_debate": random.randint(30, 65),
        "belief_update_rate": round(random.uniform(0.40, 0.75), 3),
        "voting_rules": {
            "min_confidence_to_vote": 0.25,
            "max_confidence": 0.95,
        },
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
                "nationality": nationality,
                "marital_status": random.choice(["single", "married", "married", "married"]),
                "children_count": random.choice([0, 0, 1, 2, 2, 3]),
            },
            "geo": {
                "country": "UAE",
                "emirate": city["emirate"],
                "city": city["name"],
                "city_tier": city["tier"],
                "locality_type": "urban",  # UAE is 100% urban
            },
            "language": {
                "primary": primary_lang,
                "secondary": ["en"] if primary_lang != "en" else ["ar"],
                "written_style": random.choice(["english", "native", "code_switching"]),
            },
            "education": {
                "highest_level": random.choice(["bachelor", "bachelor", "bachelor", "master", "master", "phd"]),
                "field": random.choice(["technology", "business", "engineering", "finance", "healthcare", "other"]),
            },
            "employment": {
                "occupation": random.choice([
                    "Software Engineer", "Business Analyst", "Manager", "Sales Executive",
                    "Consultant", "Banker", "Doctor", "Teacher", "Marketing Manager",
                    "Real Estate Agent", "Entrepreneur", "Accountant"
                ]),
                "industry": random.choice(["technology", "finance", "real_estate", "retail", "healthcare", "hospitality", "construction"]),
                "job_stability": random.choice(["medium", "high", "high"]),
                "work_mode": random.choice(["office", "office", "hybrid", "remote"]),
            },
            "income": {
                "monthly_income_aed": income_aed,
                "monthly_income_inr_equivalent": income_aed * 23,  # 1 AED ≈ ₹23
            },
            "household": {
                "household_type": random.choice(["nuclear", "nuclear", "nuclear", "joint"]),
                "dependents_count": random.choice([0, 0, 1, 2, 3]),
                "decision_maker": random.choice(["self", "self", "spouse", "family_consensus"]),
                "financial_responsibility": random.choice(["medium", "high", "high"]),
            },
        },
        "psychology": psychology,
        "behavior": {
            "commerce": {
                "online_purchase_frequency": random.choice(["weekly", "weekly", "daily", "monthly"]),
                "preferred_marketplaces": random.sample(
                    ["Noon", "Amazon.ae", "Namshi", "Carrefour", "Talabat", "Deliveroo", "Instashop"],
                    k=random.randint(3, 5)
                ),
                "returns_behavior": random.choice(["rarely", "sometimes", "often", "often"]),
                "brand_loyalty": random.randint(40, 90),
                "price_sensitivity": dna["price_sensitivity"],
            },
            "devices": {
                "phone_os": random.choice(["ios", "ios", "android", "android"]),
                "phone_tier": random.choice(["premium", "premium", "midrange"]),
                "network": random.choice(["5g", "5g", "4g"]),
                "data_pack_unlimited": True,  # UAE has unlimited data
            },
            "content": {
                "primary_platforms": random.sample(
                    ["Instagram", "WhatsApp", "TikTok", "YouTube", "Twitter", "LinkedIn", "Snapchat"],
                    k=random.randint(4, 6)
                ),
                "ad_tolerance": random.randint(50, 90),
                "influencer_susceptibility": random.randint(40, 85),
            },
        },
        "pains_and_goals": {
            "top_pains": random.sample([
                "Expensive shipping from abroad",
                "Limited product variety",
                "Delivery delays",
                "Return policy unclear",
                "Not enough personalization",
                "Language barriers",
            ], k=3),
            "top_goals": random.sample([
                "Maintain lifestyle standards",
                "Save for future/retirement",
                "Invest in property",
                "Travel frequently",
                "Career advancement",
                "Financial independence",
            ], k=random.randint(2, 3)),
            "category_interest": {
                "fintech": random.randint(40, 85),
                "electronics": random.randint(50, 95),
                "fashion": random.randint(40, 90),
                "beauty": random.randint(35, 85),
                "food": random.randint(50, 95),
                "health": random.randint(50, 90),
                "education": random.randint(45, 85),
                "real_estate": random.randint(40, 90),
                "automotive": random.randint(45, 90),
                "travel": random.randint(60, 98),
                "entertainment": random.randint(50, 90),
                "luxury": random.randint(30, 85),
            },
        },
        "voice": {
            "tone": random.choice(["professional", "casual", "friendly"]),
            "register": random.choice(["english", "arabic", "code_switching"]),
            "emoji_frequency": random.choice(["medium", "high", "high"]),
            "writing_quirks": {
                "uses_short_sentences": random.choice([True, False]),
                "uses_questions": random.choice([True, False]),
                "uses_caps_for_emphasis": random.choice([True, False]),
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
            "content_policy_mode": "safe_uae_consumer",
        },
        "debug": {
            "generation": {
                "seed": random.randint(100000, 999999),
                "quality_score": round(random.uniform(0.70, 0.95), 3),
            },
            "tags": [city["tier"], city["emirate"].lower().replace(" ", "_"), nationality.lower(), "uae_market"],
        },
    }

# Calculate distribution
total_weight = sum(c["population_weight"] for c in UAE_CITIES)
personas_per_weight = 50000 / total_weight

output_dir = Path("vaults/uae_50k/personas")
output_dir.mkdir(parents=True, exist_ok=True)

print(f"Output directory: {output_dir}")
print(f"Total personas: 50,000")
print(f"Cities: {len(UAE_CITIES)}\n")

persona_count = 1

for city in UAE_CITIES:
    personas_for_city = int(city["population_weight"] * personas_per_weight)
    print(f"Generating {personas_for_city} personas for {city['name']}, {city['emirate']} ({city['tier']})...")

    for i in range(personas_for_city):
        nationality = get_random_nationality()
        persona = generate_persona(persona_count, city, nationality)

        filename = output_dir / f"{persona['persona_id']}.json"
        with open(filename, "w") as f:
            json.dump(persona, f, indent=2, ensure_ascii=False)

        persona_count += 1

print(f"\n✅ Generated {persona_count - 1} personas!")
print(f"✅ Saved to: {output_dir}")

# Summary
print("\n" + "="*80)
print("SUMMARY - UAE MARKET PERSONAS")
print("="*80 + "\n")

print(f"Total personas: {persona_count - 1:,}")
print(f"Cities covered: {len(UAE_CITIES)}")
print(f"\nBy Emirate:")
emirate_counts = {}
for city in UAE_CITIES:
    count = int(city["population_weight"] * personas_per_weight)
    emirate = city["emirate"]
    emirate_counts[emirate] = emirate_counts.get(emirate, 0) + count

for emirate, count in sorted(emirate_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"  {emirate}: {count:,} personas")

print(f"\nTop Cities:")
for city in sorted(UAE_CITIES, key=lambda x: x["population_weight"], reverse=True)[:5]:
    count = int(city["population_weight"] * personas_per_weight)
    print(f"  {city['name']}: {count:,} personas")

print(f"\nNationality Mix (approximate):")
print(f"  Emirati: ~5,000 (10%)")
print(f"  Indian expats: ~15,000 (30%)")
print(f"  Pakistani expats: ~7,500 (15%)")
print(f"  Filipino expats: ~5,000 (10%)")
print(f"  Other expats: ~17,500 (35%)")

print("\n✅ UAE MARKET READY FOR EXPANSION!")
print("✅ Next: African market (Nigeria, Kenya, South Africa, Egypt)")
print()
