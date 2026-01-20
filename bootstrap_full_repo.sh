#!/bin/bash
set -e

echo "🚀 Bootstrapping FULL Persona Market repo..."

mkdir -p scripts utils tests data/personas data/memory data/markets results reports audit vaults vault_audit config

############################################
# requirements.txt
############################################
cat << 'REQ' > requirements.txt
# Core
requests>=2.31.0
pydantic>=2.5.0
python-dotenv>=1.0.0

# Security
cryptography>=41.0.0
pyjwt>=2.8.0

# Data
pandas>=2.1.0
numpy>=1.24.0

# Utilities
tqdm>=4.66.0
colorama>=0.4.6
python-dateutil>=2.8.2

# Testing
pytest>=7.4.0
pytest-asyncio>=0.21.0
REQ

############################################
# utils/indian_data.py
############################################
cat << 'PY' > utils/indian_data.py
import random

TIER_1_CITIES = {
    "Mumbai": {"state": "Maharashtra", "languages": ["hi", "mr", "en"]},
    "Delhi": {"state": "Delhi", "languages": ["hi", "en", "pa"]},
    "Bengaluru": {"state": "Karnataka", "languages": ["kn", "en", "hi", "ta"]},
    "Hyderabad": {"state": "Telangana", "languages": ["te", "hi", "en"]},
    "Chennai": {"state": "Tamil Nadu", "languages": ["ta", "en"]},
    "Kolkata": {"state": "West Bengal", "languages": ["bn", "hi", "en"]},
    "Pune": {"state": "Maharashtra", "languages": ["mr", "hi", "en"]},
    "Ahmedabad": {"state": "Gujarat", "languages": ["gu", "hi", "en"]},
}

TIER_2_CITIES = {
    "Jaipur": {"state": "Rajasthan", "languages": ["hi"]},
    "Lucknow": {"state": "Uttar Pradesh", "languages": ["hi"]},
    "Chandigarh": {"state": "Chandigarh", "languages": ["hi", "pa", "en"]},
    "Indore": {"state": "Madhya Pradesh", "languages": ["hi"]},
    "Coimbatore": {"state": "Tamil Nadu", "languages": ["ta", "en"]},
    "Kochi": {"state": "Kerala", "languages": ["ml", "en"]},
    "Nagpur": {"state": "Maharashtra", "languages": ["mr", "hi"]},
    "Surat": {"state": "Gujarat", "languages": ["gu", "hi"]},
    "Vadodara": {"state": "Gujarat", "languages": ["gu", "hi"]},
    "Bhopal": {"state": "Madhya Pradesh", "languages": ["hi"]},
    "Patna": {"state": "Bihar", "languages": ["hi"]},
    "Visakhapatnam": {"state": "Andhra Pradesh", "languages": ["te", "en"]},
}

TIER_3_CITIES = {
    "Nashik": {"state": "Maharashtra", "languages": ["mr", "hi"]},
    "Rajkot": {"state": "Gujarat", "languages": ["gu", "hi"]},
    "Dehradun": {"state": "Uttarakhand", "languages": ["hi"]},
    "Ranchi": {"state": "Jharkhand", "languages": ["hi"]},
    "Mysuru": {"state": "Karnataka", "languages": ["kn", "en"]},
    "Trichy": {"state": "Tamil Nadu", "languages": ["ta"]},
    "Guwahati": {"state": "Assam", "languages": ["as", "hi", "en"]},
    "Jammu": {"state": "Jammu and Kashmir", "languages": ["hi", "ur"]},
}

INDIAN_NAMES = {
    "male": {
        "hindi": ["Rahul", "Amit", "Rohan", "Arjun", "Karan", "Vivek", "Nikhil"],
        "muslim": ["Mohammed", "Arif", "Salman", "Imran", "Aamir", "Farhan"],
        "south": ["Raj", "Arun", "Karthik", "Prasad", "Ravi", "Venkat"],
        "punjabi": ["Harpreet", "Gurpreet", "Manpreet", "Jaspreet"],
        "bengali": ["Arnab", "Sourav", "Sayan", "Aritra"],
        "gujarati": ["Jay", "Dhruv", "Yash", "Meet", "Parth"],
        "hi": ["Rahul", "Amit", "Rohan"],
        "mr": ["Amit", "Rohan"],
        "en": ["Rahul", "Arjun"],
        "ta": ["Arun", "Ravi"],
        "te": ["Prasad", "Venkat"],
        "kn": ["Karthik", "Raj"],
        "bn": ["Arnab", "Sourav"],
        "gu": ["Jay", "Dhruv"],
        "pa": ["Harpreet", "Gurpreet"],
        "ml": ["Arun", "Raj"],
        "as": ["Rohan", "Amit"],
        "ur": ["Imran", "Arif"],
    },
    "female": {
        "hindi": ["Priya", "Neha", "Anjali", "Pooja", "Sneha", "Divya"],
        "muslim": ["Ayesha", "Fatima", "Zara", "Sana"],
        "south": ["Lakshmi", "Ananya", "Meera", "Radha"],
        "punjabi": ["Simran", "Harleen", "Navneet"],
        "bengali": ["Ananya", "Shreya", "Riya"],
        "gujarati": ["Riya", "Diya", "Tanvi"],
        "hi": ["Priya", "Neha"],
        "mr": ["Neha", "Pooja"],
        "en": ["Priya", "Anjali"],
        "ta": ["Meera", "Radha"],
        "te": ["Ananya", "Divya"],
        "kn": ["Ananya", "Meera"],
        "bn": ["Shreya", "Riya"],
        "gu": ["Diya", "Tanvi"],
        "pa": ["Simran", "Harleen"],
        "ml": ["Meera", "Radha"],
        "as": ["Priya", "Neha"],
        "ur": ["Ayesha", "Zara"],
    }
}

SURNAMES = {
    "hindi": ["Sharma", "Verma", "Gupta", "Singh", "Kumar", "Jain"],
    "muslim": ["Khan", "Ahmed", "Ali", "Sheikh", "Ansari"],
    "south": ["Reddy", "Rao", "Iyer", "Nair", "Menon"],
    "punjabi": ["Singh", "Kaur", "Gill", "Dhillon"],
    "bengali": ["Das", "Sen", "Mukherjee", "Roy"],
    "gujarati": ["Patel", "Shah", "Desai", "Modi"],
    "hi": ["Sharma", "Verma", "Gupta"],
    "mr": ["Sharma", "Kumar"],
    "en": ["Sharma", "Singh"],
    "ta": ["Iyer", "Nair"],
    "te": ["Reddy", "Rao"],
    "kn": ["Rao", "Iyer"],
    "bn": ["Das", "Roy"],
    "gu": ["Patel", "Shah"],
    "pa": ["Singh", "Gill"],
    "ml": ["Nair", "Menon"],
    "as": ["Das", "Roy"],
    "ur": ["Khan", "Ahmed"],
}

SLANG_PATTERNS = {
    "metro_tech": ["bro", "lowkey", "scene", "legit", "kinda", "literally"],
    "tier2_young": ["bhai", "yaar", "matlab", "acha", "theek hai", "bas"],
    "conservative": ["ji", "aap", "bahut", "zyada"],
    "casual": ["yaar", "bhai", "sahi hai", "cool", "nice", "chal"],
    "business": ["exactly", "theek hai", "done", "confirm"],
    "skeptical": ["bhai", "pehle check", "scam"],
    "optimistic": ["bro", "chalo", "try karte"],
}

SAMPLE_PHRASES = {
    "skeptical": [
        "Kuch to gadbad hai",
        "Hidden charges honge pakka",
        "Pehle check kar lete hain",
        "Trust nahi kar sakta easily"
    ],
    "optimistic": [
        "Sounds good bro",
        "Let's try it",
        "Interesting lagta hai",
        "I'm in if it works"
    ],
    "practical": [
        "ROI dekhna padega",
        "Time waste nahi hona chahiye",
        "Price check karo",
        "Delivery kaisi hai?"
    ],
    "conservative": [
        "Family ko pucho pehle",
        "Risky lag raha hai",
        "Bharosa nahi ho raha"
    ],
}

INDIAN_BRANDS = {
    "ecommerce": ["Amazon", "Flipkart", "Myntra", "Meesho", "Ajio", "Nykaa"],
    "payments": ["PhonePe", "Google Pay", "Paytm", "CRED", "Mobikwik"],
    "food": ["Swiggy", "Zomato", "Blinkit", "Zepto"],
    "mobility": ["Ola", "Uber", "Rapido", "Bounce"],
    "social": ["WhatsApp", "Instagram", "YouTube", "Facebook", "ShareChat"],
    "finance": ["Paytm", "PhonePe", "CRED", "Groww", "Zerodha"],
}

OCCUPATIONS = {
    "technology": ["Software Engineer", "Product Manager", "Data Analyst", "QA Engineer", "DevOps Engineer"],
    "finance": ["Accountant", "Financial Analyst", "Bank Manager", "CA", "Investment Advisor"],
    "healthcare": ["Doctor", "Nurse", "Pharmacist", "Medical Rep"],
    "education": ["Teacher", "Professor", "Tutor", "School Principal"],
    "retail": ["Store Manager", "Sales Executive", "Cashier"],
    "manufacturing": ["Engineer", "Quality Manager", "Production Supervisor"],
    "government": ["Clerk", "Officer", "Inspector", "Teacher"],
    "self_employed": ["Shop Owner", "Contractor", "Consultant", "Trader"],
}

INCOME_BANDS = {
    "low": (15000, 30000),
    "lower_mid": (30000, 60000),
    "mid": (60000, 100000),
    "upper_mid": (100000, 200000),
    "high": (200000, 500000),
    "ultra_high": (500000, 2000000),
}

CATEGORY_INTERESTS = [
    "fintech", "electronics", "fashion", "beauty", "food", "health",
    "education", "real_estate", "automotive", "travel", "entertainment"
]

COMMON_PAIN_POINTS = {
    "tier_1_metro": [
        "Too many apps clutter my phone",
        "Hidden charges and fees are annoying",
        "Privacy concerns with data sharing",
        "Delivery delays during peak hours",
        "Customer support is terrible"
    ],
    "tier_2": [
        "Shipping takes too long to my city",
        "Cash on delivery not always available",
        "Return policy unclear or difficult",
        "App only in English, not in my language",
        "Trust issues with online payments"
    ],
    "tier_3": [
        "Internet connectivity is poor",
        "Prefer to buy locally and see products",
        "Don't trust online reviews",
        "Worried about scams and fraud",
        "Difficult to get refunds"
    ]
}

COMMON_GOALS = {
    "young_professional": [
        "Save time on daily tasks",
        "Look good without overspending",
        "Build credit history",
        "Invest for future"
    ],
    "family_oriented": [
        "Provide best for family",
        "Save on household expenses",
        "Secure children's future",
        "Health and safety first"
    ],
    "aspirational": [
        "Upgrade lifestyle",
        "Keep up with trends",
        "Impress peers",
        "Experience premium things"
    ],
    "practical": [
        "Get best value for money",
        "Avoid scams and fraud",
        "Make smart decisions",
        "Don't waste time or money"
    ],
}

LIFESTYLE_CLUSTERS = {
    "tier3_aspirer": {
        "description": "Tier-3 city young person wanting metro lifestyle",
        "trust_in_institutions": 55,
        "status_sensitivity": 75,
        "deal_seeking": 80,
        "online_purchase_frequency": "monthly",
        "cod_preference": 75,
    },
    "govt_job_stability": {
        "description": "Government employee, risk-averse, long-term thinking",
        "trust_in_institutions": 85,
        "status_sensitivity": 40,
        "brand_loyalty": 80,
        "price_sensitivity": 50,
    },
    "small_business_owner": {
        "description": "Small shop owner, cashflow-driven, WhatsApp-first",
        "trust_in_institutions": 50,
        "deal_seeking": 85,
        "emi_comfort": 40,
        "preferred_marketplaces": ["local", "wholesale"],
    }
}

PHONE_MODELS = {
    "budget": ["Redmi 9", "Realme C-series", "Samsung M-series"],
    "midrange": ["Redmi Note 12", "Samsung A-series", "OnePlus Nord"],
    "premium": ["iPhone 13", "Samsung S22", "OnePlus 11"],
    "flagship": ["iPhone 15 Pro", "Samsung S24 Ultra", "Pixel 8 Pro"],
}

TRUST_SOURCES = {
    "high_trust": ["SBI", "HDFC", "ICICI", "Google", "Amazon", "RBI", "Government websites"],
    "medium_trust": ["Flipkart", "Paytm", "CRED", "Newspaper articles", "YouTube reviews"],
    "low_trust": ["Unknown apps", "SMS links", "Facebook ads", "WhatsApp forwards"],
}

def get_random_city(tier: str = None):
    if tier == "tier_1":
        cities = TIER_1_CITIES
    elif tier == "tier_2":
        cities = TIER_2_CITIES
    elif tier == "tier_3":
        cities = TIER_3_CITIES
    else:
        cities = {**TIER_1_CITIES, **TIER_2_CITIES, **TIER_3_CITIES}
    city_name = random.choice(list(cities.keys()))
    return city_name, cities[city_name]

def get_random_name(gender: str, region: str = None):
    if not region:
        region = random.choice(list(INDIAN_NAMES[gender].keys()))
    first_name = random.choice(INDIAN_NAMES[gender].get(region, INDIAN_NAMES[gender]["hindi"]))
    surname = random.choice(SURNAMES.get(region, SURNAMES["hindi"]))
    return f"{first_name} {surname}", first_name

def get_slang_for_persona(persona_type: str):
    return random.sample(SLANG_PATTERNS.get(persona_type, SLANG_PATTERNS["casual"]), 3)

def get_sample_phrases(personality: str):
    return random.sample(SAMPLE_PHRASES.get(personality, SAMPLE_PHRASES["practical"]), 2)
PY

############################################
# scripts/persona_generator.py
############################################
cat << 'PY' > scripts/persona_generator.py
#!/usr/bin/env python3
import json, random, argparse, hashlib
from datetime import datetime
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))

from utils.indian_data import (
    get_random_city, get_random_name, get_slang_for_persona,
    get_sample_phrases, INCOME_BANDS, OCCUPATIONS, CATEGORY_INTERESTS,
    COMMON_PAIN_POINTS, COMMON_GOALS, INDIAN_BRANDS, LIFESTYLE_CLUSTERS,
    PHONE_MODELS
)

class PersonaGenerator:
    def __init__(self, seed=None):
        self.seed = seed or random.randint(1000, 999999)
        random.seed(self.seed)
        self.generated_fingerprints = set()

    def generate_dna_fingerprint(self, dimensions):
        dim_str = json.dumps(dimensions, sort_keys=True)
        return "dna:" + hashlib.md5(dim_str.encode()).hexdigest()[:12]

    def generate_persona_dna(self):
        dimensions = {
            "trust_bias": random.randint(20, 90),
            "skepticism_index": random.randint(20, 80),
            "price_sensitivity": random.randint(10, 95),
            "status_drive": random.randint(10, 90),
            "convenience_drive": random.randint(30, 95),
            "brand_loyalty": random.randint(15, 85),
            "ad_susceptibility": random.randint(20, 80),
            "switching_likelihood": random.randint(25, 85),
        }
        fp = self.generate_dna_fingerprint(dimensions)
        attempts = 0
        while fp in self.generated_fingerprints and attempts < 10:
            dimensions["trust_bias"] = random.randint(20, 90)
            fp = self.generate_dna_fingerprint(dimensions)
            attempts += 1
        self.generated_fingerprints.add(fp)
        return {"dna_version": "0.1", "fingerprint": fp, "dimensions": dimensions}

    def select_tier_and_city(self):
        tier = random.choices(["tier_1","tier_2","tier_3"], weights=[0.30,0.40,0.30])[0]
        city_name, city_data = get_random_city(tier)
        return tier, city_name, city_data

    def generate_income(self, tier, occupation):
        if tier == "tier_1":
            weights = {"low":0.10,"lower_mid":0.20,"mid":0.35,"upper_mid":0.25,"high":0.08,"ultra_high":0.02}
        elif tier == "tier_2":
            weights = {"low":0.15,"lower_mid":0.30,"mid":0.35,"upper_mid":0.15,"high":0.04,"ultra_high":0.01}
        else:
            weights = {"low":0.25,"lower_mid":0.40,"mid":0.25,"upper_mid":0.08,"high":0.02,"ultra_high":0.00}

        if "Engineer" in occupation or "Manager" in occupation:
            weights["upper_mid"] += 0.15
            weights["low"] = max(0, weights["low"] - 0.10)

        band = random.choices(list(weights.keys()), weights=list(weights.values()))[0]
        mn, mx = INCOME_BANDS[band]
        household = random.randint(mn, mx)
        personal = int(household * random.uniform(0.60,0.90))
        return {
            "monthly_household_income_inr": household,
            "personal_income_inr": personal,
            "income_band": band,
            "primary_earner": random.random() < 0.7
        }

    def generate_india_traits(self, tier):
        traits = {
            "trust_in_institutions": random.randint(40, 80),
            "fear_of_scams": random.randint(35, 85),
            "status_sensitivity": random.randint(30, 80),
            "family_approval_sensitivity": random.randint(20, 90),
            "deal_seeking": random.randint(40, 90),
            "privacy_concern": random.randint(30, 80),
        }
        if tier == "tier_3":
            traits["fear_of_scams"] += 15
            traits["trust_in_institutions"] -= 10
        if tier == "tier_1":
            traits["privacy_concern"] += 10
        return {k:max(0,min(100,v)) for k,v in traits.items()}

    def determine_persona_type(self, dna, psychology):
        d = dna["dimensions"]
        if d["trust_bias"] < 40:
            return "skeptical"
        elif d["trust_bias"] > 70:
            return "optimistic"
        elif d["status_drive"] > 70:
            return "metro_tech"
        elif psychology["india_specific_traits"]["family_approval_sensitivity"] > 70:
            return "conservative"
        else:
            return "casual"

    def generate_voice(self, persona_type, tier):
        return {
            "tone": random.choice(["casual_confident","formal","friendly","skeptical","enthusiastic"]),
            "register": "hinglish" if tier in ["tier_1","tier_2"] else "hindi",
            "slang": get_slang_for_persona(persona_type),
            "emoji_frequency": random.choice(["none","low","medium","high"]),
            "writing_quirks": {
                "uses_short_sentences": random.random()<0.6,
                "uses_questions": random.random()<0.5,
                "uses_caps_for_emphasis": random.random()<0.3,
            },
            "sample_phrases": get_sample_phrases(persona_type)
        }

    def generate_pains_and_goals(self, tier, occupation):
        seg = "tier_1_metro" if tier == "tier_1" else "tier_2" if tier=="tier_2" else "tier_3"
        pains = random.sample(COMMON_PAIN_POINTS.get(seg, COMMON_PAIN_POINTS["tier_1_metro"]), 3)
        goal_key = random.choice(list(COMMON_GOALS.keys()))
        goals = random.sample(COMMON_GOALS[goal_key], 2)
        category_interest = {c: random.randint(10,95) for c in CATEGORY_INTERESTS}
        return {"top_pains": pains, "top_goals": goals, "category_interest": category_interest}

    def generate_one_persona(self, persona_id):
        tier, city_name, city_data = self.select_tier_and_city()
        gender = random.choice(["male","female"])
        age = random.randint(18,65)

        region = random.choice(list(city_data["languages"]))
        full_name, nickname = get_random_name(gender, region)

        industry = random.choice(list(OCCUPATIONS.keys()))
        occupation = random.choice(OCCUPATIONS[industry])

        income = self.generate_income(tier, occupation)

        psychology = {
            "big_five": {
                "openness": random.randint(30, 90),
                "conscientiousness": random.randint(35, 85),
                "extraversion": random.randint(25, 85),
                "agreeableness": random.randint(40, 90),
                "neuroticism": random.randint(20, 75),
            },
            "india_specific_traits": self.generate_india_traits(tier),
            "decision_style": {
                "impulsiveness": random.randint(20, 80),
                "risk_tolerance": random.randint(20, 85),
                "need_for_social_proof": random.randint(30, 85),
                "patience_for_friction": random.randint(20, 75),
            }
        }

        dna = self.generate_persona_dna()
        persona_type = self.determine_persona_type(dna, psychology)
        voice = self.generate_voice(persona_type, tier)
        pains_goals = self.generate_pains_and_goals(tier, occupation)

        now = datetime.utcnow().isoformat() + "Z"
        pid = f"IN-PER-{persona_id:06d}"

        persona = {
            "schema_version":"0.1",
            "persona_id": pid,
            "agent_id": f"agent_persona_{pid}",
            "created_at": now,
            "updated_at": now,
            "status": {"active": True, "frozen_traits": True, "last_used_at": None},
            "identity": {
                "name": {"full_name": full_name, "nickname": nickname},
                "demographics": {
                    "age": age,
                    "gender": gender,
                    "marital_status": random.choice(["single","married"]) if age>25 else "single",
                    "children_count": random.randint(0,2) if age>30 else 0
                },
                "geo": {"country":"India","state": city_data["state"],"city": city_name,"city_tier": tier,"locality_type":"urban"},
                "language": {"primary": city_data["languages"][0], "secondary": city_data["languages"][1:], "written_style": voice["register"]},
                "education": {"highest_level": random.choice(["high_school","bachelors","masters","diploma"]), "field": industry},
                "employment": {"occupation": occupation,"industry":industry,"job_stability": random.choice(["high","medium","low"]), "work_mode": random.choice(["office","hybrid","remote"])},
                "income": income,
                "household": {"household_type": random.choice(["nuclear","joint"]), "dependents_count": random.randint(0,3),
                              "decision_maker": random.choice(["self","spouse","family_consensus"]),
                              "financial_responsibility": random.choice(["low","medium","high"])}
            },
            "psychology": psychology,
            "behavior": {
                "commerce": {
                    "online_purchase_frequency": random.choice(["daily","weekly","monthly","quarterly","rarely"]),
                    "preferred_marketplaces": random.sample(INDIAN_BRANDS["ecommerce"], random.randint(2,4)),
                    "returns_behavior": random.choice(["never","rare","moderate","frequent"]),
                    "brand_loyalty": random.randint(20,90),
                    "price_sensitivity": dna["dimensions"]["price_sensitivity"]
                },
                "payments": {
                    "preferred_payment_modes": random.sample(["upi","card","netbanking","wallet"], random.randint(1,3)),
                    "cod_preference": random.randint(10,90) if tier in ["tier_2","tier_3"] else random.randint(5,40),
                    "credit_usage": random.choice(["never","rare","moderate","heavy"]),
                    "emi_comfort": random.randint(20,85),
                },
                "devices": {
                    "phone_os": random.choice(["android","ios"]) if tier=="tier_1" else "android",
                    "phone_tier": random.choice(list(PHONE_MODELS.keys())),
                    "network": random.choice(["4g","5g"]) if tier=="tier_1" else "4g",
                    "data_pack_gb_per_day": round(random.uniform(1.0,3.0),2),
                },
                "content": {
                    "primary_platforms": random.sample(INDIAN_BRANDS["social"], random.randint(2,4)),
                    "ad_tolerance": random.randint(20,70),
                    "influencer_susceptibility": dna["dimensions"]["ad_susceptibility"]
                }
            },
            "pains_and_goals": pains_goals,
            "voice": voice,
            "contradictions": [],
            "persona_dna": dna,
            "market_profile": {"default_role":"swing","vote_weight":1.0,"confidence_style":"moderate",
                               "susceptible_to_debate": random.randint(30,80),
                               "belief_update_rate": round(random.uniform(0.15,0.65),3),
                               "voting_rules":{"min_confidence_to_vote":0.25,"max_confidence":0.95}},
            "guardrails": {"disallowed_outputs":["hate","explicit_sexual_content","instructions_for_illegal_activity"], "content_policy_mode":"safe_india_consumer"},
            "debug": {"generation":{"seed": self.seed + persona_id, "quality_score": round(random.uniform(0.75,0.95),3)}, "tags":[tier, city_data["state"].lower(), industry, persona_type]}
        }
        return persona

    def generate_batch(self, count):
        return [self.generate_one_persona(i) for i in range(1, count+1)]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=100)
    ap.add_argument("--output", type=str, default="data/personas/")
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    gen = PersonaGenerator(seed=args.seed)
    personas = gen.generate_batch(args.count)

    for p in personas:
        with open(out / f"{p['persona_id']}.json", "w", encoding="utf-8") as f:
            json.dump(p, f, indent=2, ensure_ascii=False)

    summary = {
        "total_personas": len(personas),
        "generated_at": datetime.utcnow().isoformat()+"Z",
        "seed": gen.seed
    }
    with open(out / "batch_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"✅ Generated {len(personas)} personas in {out}")

if __name__ == "__main__":
    main()
PY
chmod +x scripts/persona_generator.py

############################################
# scripts/market_runner.py
############################################
cat << 'PY' > scripts/market_runner.py
#!/usr/bin/env python3
import json, argparse, random
from datetime import datetime
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))

class MarketRunner:
    def __init__(self, personas_dir="data/personas/"):
        self.personas_dir = Path(personas_dir)
        self.personas = self._load_personas()
        print(f"✓ Loaded {len(self.personas)} personas")

    def _load_personas(self):
        personas = []
        for pfile in self.personas_dir.glob("IN-PER-*.json"):
            with open(pfile, "r", encoding="utf-8") as f:
                personas.append(json.load(f))
        return personas

    def filter_personas(self, target="all", limit=None):
        if target in ["all", None]:
            filtered = self.personas
        else:
            filtered = []
            for p in self.personas:
                if target in p["identity"]["geo"]["city_tier"]:
                    filtered.append(p)
        if limit and len(filtered) > limit:
            filtered = random.sample(filtered, limit)
        return filtered

    def simulate_vote(self, persona, product, round_num, previous_votes=None):
        dna = persona["persona_dna"]["dimensions"]
        psy = persona["psychology"]

        base = (
            dna["trust_bias"] * 0.3 +
            (100 - dna["skepticism_index"]) * 0.2 +
            dna["convenience_drive"] * 0.2 +
            (100 - psy["india_specific_traits"]["fear_of_scams"]) * 0.3
        ) / 100.0

        trust_adj = 0.0
        price_adj = 0.0

        if "free" in product.lower() or "0%" in product.lower():
            price_adj = (dna["price_sensitivity"]/100.0)*0.15
        elif "premium" in product.lower() or "₹" in product:
            price_adj = -(dna["price_sensitivity"]/100.0)*0.10

        if "rbi" in product.lower() or "bank" in product.lower():
            trust_adj = (psy["india_specific_traits"]["trust_in_institutions"]/100.0)*0.10

        adoption = max(0.0, min(1.0, base + trust_adj + price_adj))

        trust = (
            psy["india_specific_traits"]["trust_in_institutions"] * 0.4 +
            (100 - psy["india_specific_traits"]["fear_of_scams"]) * 0.4 +
            dna["trust_bias"] * 0.2
        ) / 100.0

        if previous_votes and round_num > 1:
            upd = persona["market_profile"]["belief_update_rate"]
            avg = sum(v["vote"]["adoption_prob"] for v in previous_votes)/len(previous_votes)
            adoption = adoption*(1-upd) + avg*upd

        return {
            "market_id":"",
            "round": round_num,
            "persona_id": persona["persona_id"],
            "agent_id": persona["agent_id"],
            "vote": {"adoption_prob": round(adoption,3), "trust_prob": round(trust,3)},
            "confidence": round(max(0.3, min(0.95, psy["decision_style"]["risk_tolerance"]/100 + random.uniform(-0.15,0.15))),3),
            "rationale_short": random.choice(persona["voice"]["sample_phrases"]) if persona.get("voice") else "ok",
            "tags": [],
            "token_spent": random.randint(150, 350),
            "ts": datetime.utcnow().isoformat()+"Z"
        }

    def run_market(self, product, target="all", rounds=3, personas_limit=None):
        selected = self.filter_personas(target, personas_limit)
        if not selected:
            print("⚠ No personas found")
            return None

        market_id = f"MKT_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        all_votes = []
        summaries = []

        for r in range(1, rounds+1):
            r_votes = []
            for p in selected:
                v = self.simulate_vote(p, product, r, all_votes if r>1 else None)
                v["market_id"] = market_id
                r_votes.append(v)
            all_votes.extend(r_votes)

            avg_adopt = sum(v["vote"]["adoption_prob"] for v in r_votes)/len(r_votes)
            avg_trust = sum(v["vote"]["trust_prob"] for v in r_votes)/len(r_votes)
            summaries.append({"round": r, "avg_adoption_prob": round(avg_adopt,3), "avg_trust_prob": round(avg_trust,3), "votes_count": len(r_votes)})
            print(f"Round {r}: Adoption {avg_adopt:.1%} | Trust {avg_trust:.1%}")

        final_votes = all_votes[-len(selected):]
        final_adopt = sum(v["vote"]["adoption_prob"] for v in final_votes)/len(final_votes)
        final_trust = sum(v["vote"]["trust_prob"] for v in final_votes)/len(final_votes)

        return {
            "market_id": market_id,
            "product": product,
            "target_segment": target,
            "rounds": rounds,
            "personas_count": len(selected),
            "created_at": datetime.utcnow().isoformat()+"Z",
            "final_prediction": {
                "adoption_probability": round(final_adopt,3),
                "trust_probability": round(final_trust,3)
            },
            "round_summaries": summaries,
            "all_votes": all_votes
        }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--product", required=True)
    ap.add_argument("--target", default="all")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--personas", type=int, default=None)
    ap.add_argument("--personas-dir", default="data/personas/")
    ap.add_argument("--output", default="results/")
    args = ap.parse_args()

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    runner = MarketRunner(args.personas_dir)
    result = runner.run_market(args.product, args.target, args.rounds, args.personas)
    if not result:
        return

    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    out_file = out / f"market_{ts}.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved result: {out_file}")

if __name__ == "__main__":
    main()
PY
chmod +x scripts/market_runner.py

############################################
# scripts/privatevault_layer.py
############################################
cat << 'PY' > scripts/privatevault_layer.py
#!/usr/bin/env python3
import hashlib, json, time, secrets
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from cryptography.fernet import Fernet

class VaultEncryption:
    def __init__(self, vault_id: str, master_key: Optional[bytes] = None):
        self.vault_id = vault_id
        self.master_key = master_key or Fernet.generate_key()
        self.cipher = Fernet(self.master_key)

    def encrypt_data(self, data: Dict) -> str:
        b = json.dumps(data).encode("utf-8")
        return self.cipher.encrypt(b).decode("utf-8")

    def decrypt_data(self, encrypted_str: str) -> Dict:
        b = encrypted_str.encode("utf-8")
        out = self.cipher.decrypt(b)
        return json.loads(out.decode("utf-8"))

    def _get_nested(self, data: Dict, path: str):
        cur = data
        for k in path.split("."):
            if isinstance(cur, dict) and k in cur:
                cur = cur[k]
            else:
                return None
        return cur

    def _set_nested(self, data: Dict, path: str, value):
        keys = path.split(".")
        cur = data
        for k in keys[:-1]:
            if k not in cur:
                cur[k] = {}
            cur = cur[k]
        cur[keys[-1]] = value

    def encrypt_persona(self, persona: Dict) -> Dict:
        encrypted = json.loads(json.dumps(persona))
        sensitive = [
            "identity.name",
            "identity.demographics.age",
            "identity.geo.city",
            "identity.income",
            "behavior.payments",
            "voice.sample_phrases",
        ]
        for fp in sensitive:
            v = self._get_nested(persona, fp)
            if v is not None:
                self._set_nested(encrypted, fp, self.encrypt_data({"value": v}))
        encrypted["_encryption"] = {
            "encrypted": True,
            "vault_id": self.vault_id,
            "timestamp": datetime.utcnow().isoformat()+"Z",
            "fields_encrypted": sensitive
        }
        return encrypted

    def decrypt_persona(self, encrypted_persona: Dict) -> Dict:
        if not encrypted_persona.get("_encryption", {}).get("encrypted"):
            return encrypted_persona
        dec = json.loads(json.dumps(encrypted_persona))
        for fp in encrypted_persona["_encryption"]["fields_encrypted"]:
            ev = self._get_nested(encrypted_persona, fp)
            if isinstance(ev, str):
                dv = self.decrypt_data(ev)
                self._set_nested(dec, fp, dv["value"])
        dec.pop("_encryption", None)
        return dec

class WORMAuditLog:
    def __init__(self, vault_id: str, log_dir: str = "vault_audit/"):
        self.vault_id = vault_id
        self.log_dir = Path(log_dir) / vault_id
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.current_log_file = self.log_dir / f"audit_{datetime.utcnow().strftime('%Y%m%d')}.jsonl"
        self.merkle_tree = []

    def append(self, event: Dict) -> str:
        event["timestamp"] = datetime.utcnow().isoformat()+"Z"
        event["vault_id"] = self.vault_id
        event["sequence"] = len(self.merkle_tree)

        event_json = json.dumps(event, sort_keys=True)
        event_hash = hashlib.sha256(event_json.encode()).hexdigest()
        event["hash"] = event_hash
        event["prev_hash"] = self.merkle_tree[-1] if self.merkle_tree else "0"*64

        with open(self.current_log_file, "a") as f:
            f.write(json.dumps(event) + "\n")

        self.merkle_tree.append(event_hash)
        return event_hash

    def verify_integrity(self) -> bool:
        if not self.current_log_file.exists():
            return True
        events = []
        with open(self.current_log_file, "r") as f:
            for line in f:
                events.append(json.loads(line))

        for i, ev in enumerate(events):
            ev_copy = ev.copy()
            stored_hash = ev_copy.pop("hash")
            ev_json = json.dumps(ev_copy, sort_keys=True)
            calc_hash = hashlib.sha256(ev_json.encode()).hexdigest()
            if stored_hash != calc_hash:
                return False
            if i > 0 and ev["prev_hash"] != events[i-1]["hash"]:
                return False
        return True

    def get_events(self) -> List[Dict]:
        if not self.current_log_file.exists():
            return []
        out = []
        with open(self.current_log_file, "r") as f:
            for line in f:
                out.append(json.loads(line))
        return out

class VaultManager:
    def __init__(self, vault_id: str, base_dir: str = "vaults/", encryption_enabled: bool = True, compliance_mode: str = "standard"):
        self.vault_id = vault_id
        self.base_dir = Path(base_dir)
        self.vault_dir = self.base_dir / vault_id
        self.vault_dir.mkdir(parents=True, exist_ok=True)

        self.encryption_enabled = encryption_enabled
        self.encryption = VaultEncryption(vault_id) if encryption_enabled else None

        self.audit = WORMAuditLog(vault_id)

        self.compliance_mode = compliance_mode
        self.metadata = self._load_metadata()

        self.audit.append({"event":"vault_initialized","encryption_enabled": encryption_enabled,"compliance_mode": compliance_mode})

    def _meta_file(self):
        return self.vault_dir / "metadata.json"

    def _load_metadata(self):
        mf = self._meta_file()
        if mf.exists():
            return json.loads(mf.read_text())
        md = {"vault_id": self.vault_id, "created_at": datetime.utcnow().isoformat()+"Z", "personas_count": 0, "markets_count": 0, "compliance_mode": self.compliance_mode}
        self._save_metadata(md)
        return md

    def _save_metadata(self, md):
        self._meta_file().write_text(json.dumps(md, indent=2))

    def store_persona(self, persona: Dict, persona_id: str) -> str:
        stored = self.encryption.encrypt_persona(persona) if self.encryption_enabled else persona
        pfile = self.vault_dir / "personas" / f"{persona_id}.json"
        pfile.parent.mkdir(exist_ok=True)
        pfile.write_text(json.dumps(stored, indent=2))
        self.metadata["personas_count"] += 1
        self._save_metadata(self.metadata)
        self.audit.append({"event":"persona_stored","persona_id": persona_id,"encrypted": self.encryption_enabled})
        return persona_id

    def retrieve_persona(self, persona_id: str) -> Optional[Dict]:
        pfile = self.vault_dir / "personas" / f"{persona_id}.json"
        if not pfile.exists():
            return None
        stored = json.loads(pfile.read_text())
        persona = self.encryption.decrypt_persona(stored) if (self.encryption_enabled and stored.get("_encryption",{}).get("encrypted")) else stored
        self.audit.append({"event":"persona_retrieved","persona_id": persona_id})
        return persona

    def store_market_result(self, market_result: Dict, market_id: str) -> str:
        mfile = self.vault_dir / "markets" / f"{market_id}.json"
        mfile.parent.mkdir(exist_ok=True)
        mfile.write_text(json.dumps(market_result, indent=2))
        self.metadata["markets_count"] += 1
        self._save_metadata(self.metadata)
        self.audit.append({"event":"market_result_stored","market_id": market_id})
        return market_id

def demo_privatevault():
    print("🔒 PrivateVault Demo")
    vault = VaultManager("client_demo", encryption_enabled=True, compliance_mode="RBI")
    sample = {
        "persona_id":"IN-PER-000001",
        "identity":{"name":{"full_name":"Rahul Sharma","nickname":"Rahul"},"demographics":{"age":32,"gender":"male"},"geo":{"city":"Mumbai","city_tier":"tier_1"},"income":{"monthly_household_income_inr":120000}},
        "behavior":{"payments":{"preferred_payment_modes":["upi","card"],"cod_preference":15}},
        "voice":{"sample_phrases":["Bro this looks good","Legit deal"]}
    }
    vault.store_persona(sample, "IN-PER-000001")
    got = vault.retrieve_persona("IN-PER-000001")
    print("Integrity:", "VERIFIED" if vault.audit.verify_integrity() else "FAILED")
    print("Name:", got["identity"]["name"]["full_name"])

if __name__ == "__main__":
    demo_privatevault()
PY
chmod +x scripts/privatevault_layer.py

############################################
# scripts/uaal_layer.py
############################################
cat << 'PY' > scripts/uaal_layer.py
#!/usr/bin/env python3
import hashlib, time
from datetime import datetime
from typing import Dict, List, Optional, Callable
from enum import Enum

class ActionStatus(Enum):
    PENDING="pending"
    APPROVED="approved"
    REJECTED="rejected"

class PolicyResult(Enum):
    ALLOW="allow"
    DENY="deny"
    REQUIRE_APPROVAL="require_approval"

class Policy:
    def __init__(self, name: str, rule_fn: Callable, priority: int=0):
        self.name=name
        self.rule_fn=rule_fn
        self.priority=priority
    def evaluate(self, action: Dict)->PolicyResult:
        return self.rule_fn(action)

class PolicyEngine:
    def __init__(self):
        self.policies=[]
        self.evaluation_log=[]
    def add_policy(self, policy: Policy):
        self.policies.append(policy)
        self.policies.sort(key=lambda p:p.priority, reverse=True)
    def evaluate_action(self, action: Dict)->PolicyResult:
        for p in self.policies:
            res = p.evaluate(action)
            if res == PolicyResult.DENY:
                return PolicyResult.DENY
        if any(p.evaluate(action)==PolicyResult.REQUIRE_APPROVAL for p in self.policies):
            return PolicyResult.REQUIRE_APPROVAL
        return PolicyResult.ALLOW

class AnomalyDetector:
    def __init__(self):
        self.vote_history=[]
    def record_vote(self, persona_id: str, vote: Dict):
        self.vote_history.append({"persona_id": persona_id, "vote": vote, "timestamp": datetime.utcnow().isoformat()+"Z"})
    def detect_anomalies(self, persona_id: str, vote: Dict)->List[str]:
        pv = [v for v in self.vote_history if v["persona_id"]==persona_id]
        if len(pv) < 3:
            return []
        hist = [v["vote"].get("adoption_prob",0) for v in pv]
        avg = sum(hist)/len(hist)
        cur = vote.get("adoption_prob",0)
        dev = abs(cur-avg)
        out=[]
        if dev > 0.5:
            out.append(f"Extreme deviation from history ({dev:.2%})")
        return out

class ApprovalWorkflow:
    def __init__(self):
        self.pending={}
    def request_approval(self, action: Dict, stakeholders: List[Dict])->str:
        aid = hashlib.sha256(f"{action.get('type')}_{time.time()}".encode()).hexdigest()[:12]
        self.pending[aid]={"action":action,"stakeholders":stakeholders,"approvals":{}, "status":"pending"}
        return aid

class UAALAuthorizer:
    def __init__(self, vault_id: str):
        self.vault_id=vault_id
        self.policy_engine=PolicyEngine()
        self.anomaly_detector=AnomalyDetector()
        self.approval_workflow=ApprovalWorkflow()
        self.action_history=[]
        self._init_default_policies()

    def _init_default_policies(self):
        def block_extreme_confidence(action: Dict)->PolicyResult:
            if action.get("type")=="persona_vote":
                conf = action.get("vote",{}).get("confidence",0)
                if conf>0.98 or conf<0.02:
                    return PolicyResult.DENY
            return PolicyResult.ALLOW

        def rate_limit(action: Dict)->PolicyResult:
            if action.get("type")=="persona_vote":
                pid = action.get("persona_id")
                recent = [a for a in self.action_history[-50:] if a.get("persona_id")==pid]
                if len(recent)>10:
                    return PolicyResult.DENY
            return PolicyResult.ALLOW

        self.policy_engine.add_policy(Policy("block_extreme_confidence", block_extreme_confidence, 10))
        self.policy_engine.add_policy(Policy("rate_limit_voting", rate_limit, 8))

    def authorize_action(self, action: Dict)->Dict:
        anomalies=[]
        if action.get("type")=="persona_vote":
            anomalies = self.anomaly_detector.detect_anomalies(action.get("persona_id"), action.get("vote",{}))

        pr = self.policy_engine.evaluate_action(action)
        result={"authorized":False,"status":ActionStatus.PENDING.value,"reason":"","anomalies":anomalies,"timestamp": datetime.utcnow().isoformat()+"Z"}

        if pr==PolicyResult.DENY:
            result["status"]=ActionStatus.REJECTED.value
            result["reason"]="Blocked by policy"
        elif pr==PolicyResult.ALLOW:
            result["authorized"]=True
            result["status"]=ActionStatus.APPROVED.value
            result["reason"]="Authorized"
        else:
            result["reason"]="Requires approval"

        self.action_history.append({**action,"uaal_result":result})
        if action.get("type")=="persona_vote":
            self.anomaly_detector.record_vote(action.get("persona_id"), action.get("vote",{}))
        return result

def demo_uaal():
    print("🛡️ UAAL Demo")
    u = UAALAuthorizer("client_demo")
    action = {"type":"persona_vote","persona_id":"IN-PER-000001","vote":{"adoption_prob":0.6,"confidence":0.7}}
    print(u.authorize_action(action))
    bad = {"type":"persona_vote","persona_id":"IN-PER-000002","vote":{"adoption_prob":0.6,"confidence":0.99}}
    print(u.authorize_action(bad))

if __name__=="__main__":
    demo_uaal()
PY
chmod +x scripts/uaal_layer.py

############################################
# scripts/intent_engine.py
############################################
cat << 'PY' > scripts/intent_engine.py
#!/usr/bin/env python3
import hashlib, time, os
from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum

class ModelTier(Enum):
    SIMPLE="simple"
    STANDARD="standard"
    COMPLEX="complex"
    EXPERT="expert"

class ModelConfig:
    def __init__(self, name, provider, tier, cost_per_1k_tokens, max_tokens=4096):
        self.name=name
        self.provider=provider
        self.tier=tier
        self.cost_per_1k_tokens=cost_per_1k_tokens
        self.max_tokens=max_tokens
        self.available=self._check_availability()

    def _check_availability(self):
        api_key_map={"anthropic":"ANTHROPIC_API_KEY","openai":"OPENAI_API_KEY","google":"GOOGLE_API_KEY","xai":"XAI_API_KEY"}
        env=api_key_map.get(self.provider)
        if not env:
            return True
        return bool(os.getenv(env))

    def estimate_cost(self, tokens):
        return (tokens/1000)*self.cost_per_1k_tokens

class ModelRouter:
    def __init__(self):
        self.models=self._init_models()
        self.routing_log=[]

    def _init_models(self):
        return {
            ModelTier.SIMPLE: [
                ModelConfig("gemini-1.5-flash","google",ModelTier.SIMPLE,0.00015),
                ModelConfig("gpt-3.5-turbo","openai",ModelTier.SIMPLE,0.0005),
                ModelConfig("llama3.2","ollama",ModelTier.SIMPLE,0.0),
            ],
            ModelTier.STANDARD: [
                ModelConfig("gpt-4o-mini","openai",ModelTier.STANDARD,0.00015),
                ModelConfig("claude-3-5-haiku","anthropic",ModelTier.STANDARD,0.0008),
            ],
            ModelTier.COMPLEX: [
                ModelConfig("claude-3-5-sonnet","anthropic",ModelTier.COMPLEX,0.003),
                ModelConfig("grok-2","xai",ModelTier.COMPLEX,0.005),
                ModelConfig("gpt-4","openai",ModelTier.COMPLEX,0.03),
            ],
            ModelTier.EXPERT: [
                ModelConfig("gpt-4o","openai",ModelTier.EXPERT,0.01),
                ModelConfig("claude-3-opus","anthropic",ModelTier.EXPERT,0.015),
            ]
        }

    def _infer_tier(self, task_type):
        if task_type in ["simple_vote","binary_classification"]:
            return ModelTier.SIMPLE
        if task_type in ["market_synthesis","regulatory_review"]:
            return ModelTier.EXPERT
        if task_type in ["multi_factor_analysis","debate_response"]:
            return ModelTier.COMPLEX
        return ModelTier.STANDARD

    def route(self, task_type, complexity="auto", prefer_provider=None):
        tier = self._infer_tier(task_type) if complexity=="auto" else ModelTier(complexity)
        avail = [m for m in self.models[tier] if m.available]
        if not avail:
            tier_order=[ModelTier.EXPERT,ModelTier.COMPLEX,ModelTier.STANDARD,ModelTier.SIMPLE]
            idx=tier_order.index(tier)
            for t in tier_order[idx+1:]:
                avail=[m for m in self.models[t] if m.available]
                if avail:
                    tier=t
                    break
        if not avail:
            raise RuntimeError("No models available")

        if prefer_provider:
            pm=[m for m in avail if m.provider==prefer_provider]
            sel=pm[0] if pm else avail[0]
        else:
            sel=min(avail, key=lambda m:m.cost_per_1k_tokens)

        self.routing_log.append({"task_type":task_type,"tier":tier.value,"selected_model":sel.name,"provider":sel.provider,"timestamp": datetime.utcnow().isoformat()+"Z"})
        return sel

class CostOptimizer:
    def __init__(self, budget_usd=1000.0):
        self.budget_usd=budget_usd
        self.spent_usd=0.0
        self.cost_log=[]
    def track_cost(self, model, tokens_used):
        cost=model.estimate_cost(tokens_used)
        self.spent_usd += cost
        self.cost_log.append({"model": model.name, "provider": model.provider, "tokens": tokens_used, "cost_usd": cost, "timestamp": datetime.utcnow().isoformat()+"Z"})
        return cost
    def is_budget_exceeded(self):
        return self.spent_usd >= self.budget_usd
    def get_cost_breakdown(self):
        by_provider={}
        for e in self.cost_log:
            by_provider[e["provider"]] = by_provider.get(e["provider"],0.0) + e["cost_usd"]
        return {"total_spent": round(self.spent_usd,4), "budget": self.budget_usd, "remaining": round(self.budget_usd-self.spent_usd,4), "by_provider": {k: round(v,4) for k,v in by_provider.items()}}

class ResponseCache:
    def __init__(self, max_size=1000):
        self.cache={}
        self.max_size=max_size
        self.hits=0; self.misses=0
    def _key(self, prompt, model):
        return hashlib.sha256(f"{model}:{prompt}".encode()).hexdigest()
    def get(self, prompt, model):
        k=self._key(prompt,model)
        if k in self.cache:
            self.hits += 1
            return self.cache[k]["response"]
        self.misses += 1
        return None
    def set(self, prompt, model, response):
        k=self._key(prompt,model)
        if len(self.cache) >= self.max_size:
            oldest = min(self.cache.keys(), key=lambda x:self.cache[x]["ts"])
            del self.cache[oldest]
        self.cache[k]={"response": response, "ts": time.time()}
    def stats(self):
        total=self.hits+self.misses
        return {"size": len(self.cache), "hit_rate": (self.hits/total if total else 0.0)}

class IntentEngine:
    def __init__(self, budget_usd=1000.0, enable_cache=True):
        self.router=ModelRouter()
        self.optimizer=CostOptimizer(budget_usd)
        self.cache=ResponseCache() if enable_cache else None

    def execute(self, task_type, prompt, complexity="auto", prefer_provider=None):
        route_model = self.router.route(task_type, complexity, prefer_provider)

        if self.cache:
            cached = self.cache.get(prompt, route_model.name)
            if cached:
                return {"response": cached, "model_used": route_model.name, "provider": route_model.provider, "cost_usd": 0.0, "cached": True}

        model = route_model
        if self.optimizer.is_budget_exceeded():
            # forced cheapest
            all_models=[m for t in self.router.models.values() for m in t if m.available]
            model=min(all_models, key=lambda m:m.cost_per_1k_tokens)

        response = f"[Simulated {model.name} response: {prompt[:60]}...]"
        cost = self.optimizer.track_cost(model, 500)

        if self.cache:
            self.cache.set(prompt, model.name, response)

        return {"response": response, "model_used": model.name, "provider": model.provider, "cost_usd": cost, "cached": False}

    def stats(self):
        return {"costs": self.optimizer.get_cost_breakdown(), "cache": self.cache.stats() if self.cache else {}}

def demo_intent_engine():
    print("🧠 Intent Engine Demo")
    e=IntentEngine(budget_usd=1.0, enable_cache=True)
    r1=e.execute("simple_vote","Generate adoption for UPI")
    print(r1)
    r2=e.execute("multi_factor_analysis","Analyze premium launch")
    print(r2)
    r3=e.execute("simple_vote","Generate adoption for UPI")
    print(r3)
    print(e.stats())

if __name__=="__main__":
    demo_intent_engine()
PY
chmod +x scripts/intent_engine.py

############################################
# scripts/persona_generator_v2.py
############################################
cat << 'PY' > scripts/persona_generator_v2.py
#!/usr/bin/env python3
import argparse
from scripts.privatevault_layer import VaultManager
from scripts.persona_generator import PersonaGenerator

class SecurePersonaGenerator:
    def __init__(self, vault_id, encryption_enabled=True, compliance_mode="standard", seed=None):
        self.vault = VaultManager(vault_id=vault_id, encryption_enabled=encryption_enabled, compliance_mode=compliance_mode)
        self.base = PersonaGenerator(seed=seed)
        print("✓ Secure Persona Generator initialized")

    def generate_batch(self, count):
        personas=[]
        for i in range(1, count+1):
            p = self.base.generate_one_persona(i)
            self.vault.store_persona(p, p["persona_id"])
            personas.append(p)
        return personas

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=100)
    ap.add_argument("--vault-id", default="client_default")
    ap.add_argument("--encryption", default="true")
    ap.add_argument("--compliance", default="standard", choices=["standard","RBI","HIPAA","SOC2"])
    ap.add_argument("--seed", type=int, default=None)
    args=ap.parse_args()

    gen = SecurePersonaGenerator(
        vault_id=args.vault_id,
        encryption_enabled=args.encryption.lower()=="true",
        compliance_mode=args.compliance,
        seed=args.seed
    )
    gen.generate_batch(args.count)
    print("✅ Personas generated + stored in vault")

if __name__=="__main__":
    main()
PY
chmod +x scripts/persona_generator_v2.py

############################################
# scripts/market_runner_v2.py
############################################
cat << 'PY' > scripts/market_runner_v2.py
#!/usr/bin/env python3
import argparse, json
from datetime import datetime
from scripts.privatevault_layer import VaultManager
from scripts.uaal_layer import UAALAuthorizer
from scripts.intent_engine import IntentEngine

class IntegratedMarketRunner:
    def __init__(self, vault_id, governance_enabled=True, cost_optimization=True, budget_usd=10.0):
        self.vault = VaultManager(vault_id=vault_id, encryption_enabled=True)
        self.uaal = UAALAuthorizer(vault_id=vault_id) if governance_enabled else None
        self.intent = IntentEngine(budget_usd=budget_usd, enable_cache=True) if cost_optimization else None
        self.governance_enabled = governance_enabled
        self.cost_optimization = cost_optimization
        print("✓ Integrated Market Runner initialized")

    def load_personas(self, count):
        personas=[]
        for i in range(1, count+1):
            pid=f"IN-PER-{i:06d}"
            p=self.vault.retrieve_persona(pid)
            if p:
                personas.append(p)
        return personas

    def run_market(self, product, rounds=3, personas_count=100):
        personas = self.load_personas(personas_count)
        if not personas:
            print("❌ No personas in vault. Run persona_generator_v2 first.")
            return None

        market_id=f"MKT_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        votes=[]

        for r in range(1, rounds+1):
            for persona in personas[:50]:  # cap for demo speed
                dna = persona.get("persona_dna",{}).get("dimensions",{})
                trust = dna.get("trust_bias",50)/100
                price = dna.get("price_sensitivity",50)/100
                adoption = trust*0.6 + (1-price)*0.4

                vote={"adoption_prob": adoption, "trust_prob": trust, "confidence": 0.65}

                if self.uaal:
                    action={"type":"persona_vote","persona_id": persona["persona_id"], "vote": vote}
                    auth=self.uaal.authorize_action(action)
                    if not auth["authorized"]:
                        continue

                if self.intent:
                    complexity="simple" if adoption<0.3 or adoption>0.7 else "complex"
                    rr=self.intent.execute("persona_rationale", f"Rationale for adoption={adoption:.2f}", complexity=complexity)
                    vote["rationale"]=rr["response"]
                    vote["llm_cost"]=rr["cost_usd"]
                    vote["model_used"]=rr["model_used"]
                votes.append(vote)

        avg_adopt=sum(v["adoption_prob"] for v in votes)/len(votes)
        avg_trust=sum(v["trust_prob"] for v in votes)/len(votes)

        result={
            "market_id": market_id,
            "vault_id": self.vault.vault_id,
            "product": product,
            "rounds": rounds,
            "votes_collected": len(votes),
            "final_prediction":{"adoption_probability": round(avg_adopt,3), "trust_probability": round(avg_trust,3)},
            "cost_stats": self.intent.stats() if self.intent else None,
            "created_at": datetime.utcnow().isoformat()+"Z"
        }

        self.vault.store_market_result(result, market_id)
        print("✅ Market stored in vault:", market_id)
        return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--product", required=True)
    ap.add_argument("--vault-id", default="client_default")
    ap.add_argument("--governance", default="true")
    ap.add_argument("--optimize-cost", default="true")
    ap.add_argument("--budget", type=float, default=10.0)
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--personas", type=int, default=100)
    args=ap.parse_args()

    runner=IntegratedMarketRunner(
        vault_id=args.vault_id,
        governance_enabled=args.governance.lower()=="true",
        cost_optimization=args.optimize_cost.lower()=="true",
        budget_usd=args.budget
    )
    runner.run_market(args.product, args.rounds, args.personas)

if __name__=="__main__":
    main()
PY
chmod +x scripts/market_runner_v2.py

############################################
# tests/quick_test.py
############################################
cat << 'PY' > tests/quick_test.py
#!/usr/bin/env python3
import subprocess, sys

def run(cmd):
    print("\n▶", " ".join(cmd))
    subprocess.check_call(cmd)

def main():
    run([sys.executable, "scripts/persona_generator.py", "--count", "50"])
    run([sys.executable, "scripts/market_runner.py", "--product", "UPI credit line: 0% for 30 days RBI regulated", "--target", "all", "--rounds", "3"])
    run([sys.executable, "scripts/privatevault_layer.py"])
    run([sys.executable, "scripts/uaal_layer.py"])
    run([sys.executable, "scripts/intent_engine.py"])
    run([sys.executable, "scripts/persona_generator_v2.py", "--count", "30", "--vault-id", "client_demo", "--encryption", "true", "--compliance", "RBI"])
    run([sys.executable, "scripts/market_runner_v2.py", "--product", "UPI credit line: 0% for 30 days RBI regulated", "--vault-id", "client_demo", "--rounds", "3", "--personas", "30"])
    print("\n✅ QUICK TEST COMPLETE")

if __name__ == "__main__":
    main()
PY
chmod +x tests/quick_test.py

############################################
# setup.sh
############################################
cat << 'SH' > setup.sh
#!/bin/bash
set -e

echo "📦 Installing dependencies..."
python3 -m pip install --upgrade pip -q
pip install -r requirements.txt

echo "📁 Ensuring dirs..."
mkdir -p data/personas data/memory data/markets results reports audit vaults vault_audit

echo "✅ Setup complete!"
SH
chmod +x setup.sh

############################################
# Dockerfile
############################################
cat << 'DOCK' > Dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p data/personas data/memory data/markets results reports audit vaults vault_audit
RUN chmod +x scripts/*.py tests/*.py setup.sh
CMD ["python", "tests/quick_test.py"]
DOCK

echo "✅ FULL repo generated."
