#!/usr/bin/env python3
"""
Generate 56,000 Indian personas from 100 different cities
560 personas per city
"""

import json
import random
from pathlib import Path
from datetime import datetime

print("\n" + "="*80)
print("GENERATING 56,000 INDIAN PERSONAS FROM 100 CITIES")
print("="*80 + "\n")

# 100 Indian cities across all tiers
CITIES_100 = [
    # Tier 1 (8 cities)
    {"name": "Mumbai", "state": "Maharashtra", "tier": "tier_1"},
    {"name": "Delhi", "state": "Delhi", "tier": "tier_1"},
    {"name": "Bangalore", "state": "Karnataka", "tier": "tier_1"},
    {"name": "Hyderabad", "state": "Telangana", "tier": "tier_1"},
    {"name": "Ahmedabad", "state": "Gujarat", "tier": "tier_1"},
    {"name": "Chennai", "state": "Tamil Nadu", "tier": "tier_1"},
    {"name": "Kolkata", "state": "West Bengal", "tier": "tier_1"},
    {"name": "Pune", "state": "Maharashtra", "tier": "tier_1"},

    # Tier 2 (42 cities)
    {"name": "Jaipur", "state": "Rajasthan", "tier": "tier_2"},
    {"name": "Surat", "state": "Gujarat", "tier": "tier_2"},
    {"name": "Lucknow", "state": "Uttar Pradesh", "tier": "tier_2"},
    {"name": "Kanpur", "state": "Uttar Pradesh", "tier": "tier_2"},
    {"name": "Nagpur", "state": "Maharashtra", "tier": "tier_2"},
    {"name": "Indore", "state": "Madhya Pradesh", "tier": "tier_2"},
    {"name": "Thane", "state": "Maharashtra", "tier": "tier_2"},
    {"name": "Bhopal", "state": "Madhya Pradesh", "tier": "tier_2"},
    {"name": "Visakhapatnam", "state": "Andhra Pradesh", "tier": "tier_2"},
    {"name": "Pimpri-Chinchwad", "state": "Maharashtra", "tier": "tier_2"},
    {"name": "Patna", "state": "Bihar", "tier": "tier_2"},
    {"name": "Vadodara", "state": "Gujarat", "tier": "tier_2"},
    {"name": "Ghaziabad", "state": "Uttar Pradesh", "tier": "tier_2"},
    {"name": "Ludhiana", "state": "Punjab", "tier": "tier_2"},
    {"name": "Agra", "state": "Uttar Pradesh", "tier": "tier_2"},
    {"name": "Nashik", "state": "Maharashtra", "tier": "tier_2"},
    {"name": "Faridabad", "state": "Haryana", "tier": "tier_2"},
    {"name": "Meerut", "state": "Uttar Pradesh", "tier": "tier_2"},
    {"name": "Rajkot", "state": "Gujarat", "tier": "tier_2"},
    {"name": "Kalyan-Dombivali", "state": "Maharashtra", "tier": "tier_2"},
    {"name": "Vasai-Virar", "state": "Maharashtra", "tier": "tier_2"},
    {"name": "Varanasi", "state": "Uttar Pradesh", "tier": "tier_2"},
    {"name": "Srinagar", "state": "Jammu and Kashmir", "tier": "tier_2"},
    {"name": "Aurangabad", "state": "Maharashtra", "tier": "tier_2"},
    {"name": "Dhanbad", "state": "Jharkhand", "tier": "tier_2"},
    {"name": "Amritsar", "state": "Punjab", "tier": "tier_2"},
    {"name": "Navi Mumbai", "state": "Maharashtra", "tier": "tier_2"},
    {"name": "Allahabad", "state": "Uttar Pradesh", "tier": "tier_2"},
    {"name": "Ranchi", "state": "Jharkhand", "tier": "tier_2"},
    {"name": "Howrah", "state": "West Bengal", "tier": "tier_2"},
    {"name": "Coimbatore", "state": "Tamil Nadu", "tier": "tier_2"},
    {"name": "Jabalpur", "state": "Madhya Pradesh", "tier": "tier_2"},
    {"name": "Gwalior", "state": "Madhya Pradesh", "tier": "tier_2"},
    {"name": "Vijayawada", "state": "Andhra Pradesh", "tier": "tier_2"},
    {"name": "Jodhpur", "state": "Rajasthan", "tier": "tier_2"},
    {"name": "Madurai", "state": "Tamil Nadu", "tier": "tier_2"},
    {"name": "Raipur", "state": "Chhattisgarh", "tier": "tier_2"},
    {"name": "Kota", "state": "Rajasthan", "tier": "tier_2"},
    {"name": "Chandigarh", "state": "Chandigarh", "tier": "tier_2"},
    {"name": "Guwahati", "state": "Assam", "tier": "tier_2"},
    {"name": "Solapur", "state": "Maharashtra", "tier": "tier_2"},
    {"name": "Hubballi-Dharwad", "state": "Karnataka", "tier": "tier_2"},
    {"name": "Tiruchirappalli", "state": "Tamil Nadu", "tier": "tier_2"},

    # Tier 3 (50 cities)
    {"name": "Bareilly", "state": "Uttar Pradesh", "tier": "tier_3"},
    {"name": "Mysore", "state": "Karnataka", "tier": "tier_3"},
    {"name": "Tiruppur", "state": "Tamil Nadu", "tier": "tier_3"},
    {"name": "Gurgaon", "state": "Haryana", "tier": "tier_3"},
    {"name": "Aligarh", "state": "Uttar Pradesh", "tier": "tier_3"},
    {"name": "Jalandhar", "state": "Punjab", "tier": "tier_3"},
    {"name": "Bhubaneswar", "state": "Odisha", "tier": "tier_3"},
    {"name": "Salem", "state": "Tamil Nadu", "tier": "tier_3"},
    {"name": "Mira-Bhayandar", "state": "Maharashtra", "tier": "tier_3"},
    {"name": "Warangal", "state": "Telangana", "tier": "tier_3"},
    {"name": "Thiruvananthapuram", "state": "Kerala", "tier": "tier_3"},
    {"name": "Guntur", "state": "Andhra Pradesh", "tier": "tier_3"},
    {"name": "Bhiwandi", "state": "Maharashtra", "tier": "tier_3"},
    {"name": "Saharanpur", "state": "Uttar Pradesh", "tier": "tier_3"},
    {"name": "Gorakhpur", "state": "Uttar Pradesh", "tier": "tier_3"},
    {"name": "Bikaner", "state": "Rajasthan", "tier": "tier_3"},
    {"name": "Amravati", "state": "Maharashtra", "tier": "tier_3"},
    {"name": "Noida", "state": "Uttar Pradesh", "tier": "tier_3"},
    {"name": "Jamshedpur", "state": "Jharkhand", "tier": "tier_3"},
    {"name": "Bhilai", "state": "Chhattisgarh", "tier": "tier_3"},
    {"name": "Cuttack", "state": "Odisha", "tier": "tier_3"},
    {"name": "Firozabad", "state": "Uttar Pradesh", "tier": "tier_3"},
    {"name": "Kochi", "state": "Kerala", "tier": "tier_3"},
    {"name": "Nellore", "state": "Andhra Pradesh", "tier": "tier_3"},
    {"name": "Bhavnagar", "state": "Gujarat", "tier": "tier_3"},
    {"name": "Dehradun", "state": "Uttarakhand", "tier": "tier_3"},
    {"name": "Durgapur", "state": "West Bengal", "tier": "tier_3"},
    {"name": "Asansol", "state": "West Bengal", "tier": "tier_3"},
    {"name": "Rourkela", "state": "Odisha", "tier": "tier_3"},
    {"name": "Nanded", "state": "Maharashtra", "tier": "tier_3"},
    {"name": "Kolhapur", "state": "Maharashtra", "tier": "tier_3"},
    {"name": "Ajmer", "state": "Rajasthan", "tier": "tier_3"},
    {"name": "Akola", "state": "Maharashtra", "tier": "tier_3"},
    {"name": "Gulbarga", "state": "Karnataka", "tier": "tier_3"},
    {"name": "Jamnagar", "state": "Gujarat", "tier": "tier_3"},
    {"name": "Ujjain", "state": "Madhya Pradesh", "tier": "tier_3"},
    {"name": "Loni", "state": "Uttar Pradesh", "tier": "tier_3"},
    {"name": "Siliguri", "state": "West Bengal", "tier": "tier_3"},
    {"name": "Jhansi", "state": "Uttar Pradesh", "tier": "tier_3"},
    {"name": "Ulhasnagar", "state": "Maharashtra", "tier": "tier_3"},
    {"name": "Jammu", "state": "Jammu and Kashmir", "tier": "tier_3"},
    {"name": "Sangli-Miraj", "state": "Maharashtra", "tier": "tier_3"},
    {"name": "Mangalore", "state": "Karnataka", "tier": "tier_3"},
    {"name": "Erode", "state": "Tamil Nadu", "tier": "tier_3"},
    {"name": "Belgaum", "state": "Karnataka", "tier": "tier_3"},
    {"name": "Ambattur", "state": "Tamil Nadu", "tier": "tier_3"},
    {"name": "Tirunelveli", "state": "Tamil Nadu", "tier": "tier_3"},
    {"name": "Malegaon", "state": "Maharashtra", "tier": "tier_3"},
    {"name": "Gaya", "state": "Bihar", "tier": "tier_3"},
    {"name": "Udaipur", "state": "Rajasthan", "tier": "tier_3"},
]

def generate_persona(persona_num, city):
    """Generate a single persona"""

    persona_id = f"IN-PER-{persona_num:06d}"

    # Random demographics
    age = random.choice([18, 21, 24, 27, 30, 33, 36, 39, 42, 45, 48, 52, 55, 58, 62, 65])
    gender = random.choice(["male", "female"])

    # Income based on city tier
    if city["tier"] == "tier_1":
        income = random.choice([20000, 30000, 45000, 60000, 80000, 100000, 125000, 150000, 200000, 300000])
    elif city["tier"] == "tier_2":
        income = random.choice([15000, 20000, 28000, 38000, 50000, 65000, 85000, 110000])
    else:  # tier_3
        income = random.choice([12000, 15000, 18000, 25000, 35000, 45000, 60000, 75000])

    # Random DNA traits (0-100 scale)
    dna = {
        "trust_bias": random.randint(15, 90),
        "skepticism_index": random.randint(15, 85),
        "price_sensitivity": random.randint(25, 98),
        "status_drive": random.randint(10, 75),
        "convenience_drive": random.randint(35, 98),
        "brand_loyalty": random.randint(25, 88),
        "ad_susceptibility": random.randint(10, 80),
        "switching_likelihood": random.randint(20, 80),
    }

    # Psychology (0-100 scale)
    psychology = {
        "big_five": {
            "openness": random.randint(25, 85),
            "conscientiousness": random.randint(35, 90),
            "extraversion": random.randint(25, 85),
            "agreeableness": random.randint(45, 92),
            "neuroticism": random.randint(15, 75),
        },
        "india_specific_traits": {
            "trust_in_institutions": random.randint(35, 80),
            "fear_of_scams": random.randint(35, 90),
            "status_sensitivity": random.randint(25, 75),
            "family_approval_sensitivity": random.randint(35, 85),
            "deal_seeking": random.randint(55, 98),
            "privacy_concern": random.randint(45, 92),
        },
        "decision_style": {
            "impulsiveness": random.randint(15, 75),
            "risk_tolerance": random.randint(25, 85),
            "need_for_social_proof": random.randint(45, 92),
            "patience_for_friction": random.randint(15, 65),
        },
    }

    # Market profile
    market_profile = {
        "default_role": random.choice(["swing", "swing", "swing", "early_adopter", "skeptic", "laggard"]),
        "vote_weight": 1.0,
        "confidence_style": random.choice(["moderate", "moderate", "high", "low"]),
        "susceptible_to_debate": random.randint(25, 75),
        "belief_update_rate": round(random.uniform(0.35, 0.85), 3),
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
                "marital_status": random.choice(["single", "single", "married", "married", "married"]),
                "children_count": random.choice([0, 0, 0, 1, 1, 2, 2, 3]),
            },
            "geo": {
                "country": "India",
                "state": city["state"],
                "city": city["name"],
                "city_tier": city["tier"],
                "locality_type": random.choice(["urban", "urban", "urban", "suburban", "rural"]),
            },
            "language": {
                "primary": random.choice(["hi", "hi", "en", "ta", "te", "mr", "gu", "bn", "kn", "ml"]),
                "secondary": [],
                "written_style": random.choice(["hinglish", "hinglish", "english", "native"]),
            },
            "education": {
                "highest_level": random.choice([
                    "high_school", "high_school", "diploma", "bachelor", "bachelor", "bachelor", "master", "phd"
                ]),
                "field": random.choice(["technology", "business", "arts", "engineering", "science", "commerce", "other"]),
            },
            "employment": {
                "occupation": random.choice([
                    "Software Engineer", "Business Owner", "Teacher", "Student", "Doctor",
                    "Sales Executive", "Manager", "Consultant", "Analyst", "Accountant",
                    "Lawyer", "Banker", "Retailer", "Freelancer", "Government Employee"
                ]),
                "industry": random.choice(["technology", "retail", "education", "finance", "healthcare", "government", "other"]),
                "job_stability": random.choice(["low", "medium", "medium", "high"]),
                "work_mode": random.choice(["office", "office", "hybrid", "remote", "field"]),
            },
            "income": {
                "monthly_household_income_inr": income,
            },
            "household": {
                "household_type": random.choice(["nuclear", "nuclear", "joint", "extended"]),
                "dependents_count": random.choice([0, 0, 1, 2, 2, 3, 4]),
                "decision_maker": random.choice(["self", "self", "family_consensus", "spouse", "parent"]),
                "financial_responsibility": random.choice(["low", "medium", "medium", "high"]),
            },
        },
        "psychology": psychology,
        "behavior": {
            "commerce": {
                "online_purchase_frequency": random.choice(["never", "rarely", "monthly", "weekly", "weekly", "daily"]),
                "preferred_marketplaces": random.sample(
                    ["Amazon", "Flipkart", "Myntra", "Meesho", "Ajio", "Nykaa", "Snapdeal", "Paytm Mall"],
                    k=random.randint(2, 5)
                ),
                "returns_behavior": random.choice(["never", "rarely", "sometimes", "often"]),
                "brand_loyalty": random.randint(25, 90),
                "price_sensitivity": random.randint(25, 98),
            },
            "devices": {
                "phone_os": random.choice(["android", "android", "android", "android", "ios"]),
                "phone_tier": random.choice(["budget", "budget", "midrange", "midrange", "premium"]),
                "network": random.choice(["3g", "4g", "4g", "4g", "5g"]),
                "data_pack_gb_per_day": round(random.uniform(0.5, 4.0), 1),
            },
            "content": {
                "primary_platforms": random.sample(
                    ["Instagram", "WhatsApp", "Facebook", "YouTube", "Twitter", "LinkedIn", "Telegram", "ShareChat"],
                    k=random.randint(3, 5)
                ),
                "ad_tolerance": random.randint(30, 95),
                "influencer_susceptibility": random.randint(15, 80),
            },
        },
        "pains_and_goals": {
            "top_pains": random.sample([
                "App only in English",
                "Trust issues with online payments",
                "High shipping costs",
                "Return policy unclear",
                "Hidden charges",
                "Poor customer service",
                "Slow delivery",
                "Product quality concerns",
                "Privacy concerns",
            ], k=3),
            "top_goals": random.sample([
                "Save money for family",
                "Provide best for family",
                "Secure children's future",
                "Buy house/property",
                "Career growth",
                "Financial independence",
                "Better lifestyle",
            ], k=random.randint(2, 3)),
            "category_interest": {
                "fintech": random.randint(15, 85),
                "electronics": random.randint(25, 95),
                "fashion": random.randint(15, 85),
                "beauty": random.randint(10, 75),
                "food": random.randint(25, 95),
                "health": random.randint(35, 98),
                "education": random.randint(45, 98),
                "real_estate": random.randint(35, 95),
                "automotive": random.randint(25, 85),
                "travel": random.randint(15, 85),
                "entertainment": random.randint(25, 90),
            },
        },
        "voice": {
            "tone": random.choice(["formal", "formal", "casual", "casual", "friendly"]),
            "register": random.choice(["hinglish", "hinglish", "english", "native", "code_switching"]),
            "slang": random.sample(["yaar", "bro", "dude", "nice", "cool", "awesome", "boss", "bhai"], k=3),
            "emoji_frequency": random.choice(["none", "low", "medium", "high", "high"]),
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
            "content_policy_mode": "safe_india_consumer",
        },
        "debug": {
            "generation": {
                "seed": random.randint(100000, 999999),
                "quality_score": round(random.uniform(0.65, 0.98), 3),
            },
            "tags": [city["tier"], city["state"].lower().replace(" ", "_"), "production_56k"],
        },
    }

# Main generation
output_dir = Path("vaults/production_56k/personas")
output_dir.mkdir(parents=True, exist_ok=True)

print(f"Output directory: {output_dir}")
print(f"Total cities: {len(CITIES_100)}")
print(f"Personas per city: 560")
print(f"Total personas: 56,000\n")

personas_per_city = 560
persona_count = 1

for idx, city in enumerate(CITIES_100, 1):
    print(f"[{idx}/{len(CITIES_100)}] Generating {personas_per_city} personas for {city['name']}, {city['state']} ({city['tier']})...")

    for i in range(personas_per_city):
        persona = generate_persona(persona_count, city)

        filename = output_dir / f"{persona['persona_id']}.json"
        with open(filename, "w") as f:
            json.dump(persona, f, indent=2, ensure_ascii=False)

        persona_count += 1

    # Progress indicator every 10 cities
    if idx % 10 == 0:
        print(f"   Progress: {persona_count - 1} personas generated ({(persona_count-1)/560:.1f}% complete)")

print(f"\n✅ Generated {persona_count - 1} personas!")
print(f"✅ Saved to: {output_dir}")

# Summary
print("\n" + "="*80)
print("SUMMARY")
print("="*80 + "\n")

tier_counts = {
    "tier_1": len([c for c in CITIES_100 if c["tier"] == "tier_1"]) * personas_per_city,
    "tier_2": len([c for c in CITIES_100 if c["tier"] == "tier_2"]) * personas_per_city,
    "tier_3": len([c for c in CITIES_100 if c["tier"] == "tier_3"]) * personas_per_city,
}

print(f"Total personas: {persona_count - 1:,}")
print(f"Cities covered: {len(CITIES_100)}")
print(f"Personas per city: {personas_per_city}")
print(f"\nBy tier:")
print(f"  Tier 1 cities: {len([c for c in CITIES_100 if c['tier'] == 'tier_1'])} cities × {personas_per_city} = {tier_counts['tier_1']:,} personas")
print(f"  Tier 2 cities: {len([c for c in CITIES_100 if c['tier'] == 'tier_2'])} cities × {personas_per_city} = {tier_counts['tier_2']:,} personas")
print(f"  Tier 3 cities: {len([c for c in CITIES_100 if c['tier'] == 'tier_3'])} cities × {personas_per_city} = {tier_counts['tier_3']:,} personas")

print("\n✅ GENERATION COMPLETE!")
print(f"✅ Location: {output_dir}")
print("\nNext: Commit and push to GitHub\n")
