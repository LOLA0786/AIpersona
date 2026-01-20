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
