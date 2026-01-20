from __future__ import annotations

import os
import json
import random
from hashlib import sha256
from datetime import datetime, timezone

from configs.india_reference_data import (
    get_random_city,
    get_random_name,
    get_slang_for_persona,
    get_sample_phrases,
    INCOME_BANDS,
    CATEGORY_INTERESTS,
    COMMON_PAIN_POINTS,
    COMMON_GOALS,
    LIFESTYLE_CLUSTERS,
)
from schemas.persona_schema_v0_1 import Persona


def utc_now():
    return datetime.now(timezone.utc)


def iso_now():
    return utc_now().isoformat()


def clamp(x: int, lo: int = 0, hi: int = 100) -> int:
    return max(lo, min(hi, x))


def rand_between(a: int, b: int) -> int:
    return random.randint(a, b)


def pick_income_band():
    band = random.choice(list(INCOME_BANDS.keys()))
    lo, hi = INCOME_BANDS[band]
    hh = rand_between(lo, hi)
    personal = int(hh * random.uniform(0.5, 0.9))
    return band, hh, personal


def dna_fingerprint(seed: str) -> str:
    return "dna:" + sha256(seed.encode("utf-8")).hexdigest()[:12]


def persona_role_from_traits(fear_of_scams: int, openness: int) -> str:
    if fear_of_scams > 70:
        return "skeptic"
    if openness > 70 and fear_of_scams < 45:
        return "optimist"
    return "swing"


def choose_persona_type(city_tier: str) -> str:
    if city_tier == "tier_1":
        return random.choice(["metro_tech", "casual", "business"])
    if city_tier == "tier_2":
        return random.choice(["tier2_young", "casual", "business"])
    return random.choice(["conservative", "casual"])


def inject_category_interests():
    interests = {}
    for c in CATEGORY_INTERESTS:
        interests[c] = rand_between(10, 85)
    # boost fintech + ecommerce generally
    interests["fintech"] = clamp(interests["fintech"] + rand_between(5, 25))
    interests["electronics"] = clamp(interests["electronics"] + rand_between(0, 15))
    return interests


def pick_pains(city_tier: str, work_mode: str):
    pains = []
    if city_tier == "tier_1":
        pains += random.sample(COMMON_PAIN_POINTS["tier_1_metro"], 2)
    elif city_tier == "tier_2":
        pains += random.sample(COMMON_PAIN_POINTS["tier_2"], 2)
    else:
        pains += random.sample(COMMON_PAIN_POINTS["tier_3"], 2)

    if work_mode in ("office", "hybrid", "remote"):
        pains += random.sample(COMMON_PAIN_POINTS["salaried"], 1)
    else:
        pains += random.sample(COMMON_PAIN_POINTS["self_employed"], 1)

    return list(dict.fromkeys(pains))[:4]


def pick_goals(age: int):
    if age <= 28:
        goals = random.sample(COMMON_GOALS["young_professional"], 2)
        goals += random.sample(COMMON_GOALS["aspirational"], 1)
    else:
        goals = random.sample(COMMON_GOALS["practical"], 2)
        goals += random.sample(COMMON_GOALS["family_oriented"], 1)
    return list(dict.fromkeys(goals))[:4]


def apply_cluster_overrides(base: dict, cluster_key: str):
    """
    Applies lifestyle cluster overrides to trait fields.
    This is how we ensure diversity and realism.
    """
    cluster = LIFESTYLE_CLUSTERS.get(cluster_key)
    if not cluster:
        return base

    # override key traits if present
    t = base["psychology"]["india_specific_traits"]
    d = base["psychology"]["decision_style"]
    c = base["behavior"]["commerce"]
    p = base["behavior"]["payments"]
    cont = base["behavior"]["content"]

    # trait overrides
    if "trust_in_institutions" in cluster:
        t["trust_in_institutions"] = cluster["trust_in_institutions"]
    if "fear_of_scams" in cluster:
        t["fear_of_scams"] = cluster["fear_of_scams"]
    if "status_sensitivity" in cluster:
        t["status_sensitivity"] = cluster["status_sensitivity"]
    if "family_approval_sensitivity" in cluster:
        t["family_approval_sensitivity"] = cluster["family_approval_sensitivity"]
    if "deal_seeking" in cluster:
        t["deal_seeking"] = cluster["deal_seeking"]

    # behavior overrides
    if "online_purchase_frequency" in cluster:
        c["online_purchase_frequency"] = cluster["online_purchase_frequency"]
    if "brand_loyalty" in cluster:
        c["brand_loyalty"] = cluster["brand_loyalty"]
    if "price_sensitivity" in cluster:
        c["price_sensitivity"] = cluster["price_sensitivity"]
    if "cod_preference" in cluster:
        p["cod_preference"] = cluster["cod_preference"]
    if "emi_comfort" in cluster:
        p["emi_comfort"] = cluster["emi_comfort"]
    if "influencer_susceptibility" in cluster:
        cont["influencer_susceptibility"] = cluster["influencer_susceptibility"]
    if "ad_tolerance" in cluster:
        cont["ad_tolerance"] = cluster["ad_tolerance"]

    # decision style overrides
    if "patience_for_friction" in cluster:
        d["patience_for_friction"] = cluster["patience_for_friction"]

    # income band override (optional)
    if "income_band" in cluster:
        base["identity"]["income"]["income_band"] = cluster["income_band"]

    base["debug"]["tags"].append(f"cluster:{cluster_key}")
    return base


def build_persona(persona_id: str, tier: str = None, cluster: str = None):
    gender = random.choice(["male", "female"])
    city, city_meta = get_random_city(tier=tier)
    state = city_meta["state"]
    langs = city_meta["languages"]

    region = random.choice(["hindi", "south", "gujarati", "bengali", "muslim", "punjabi"])
    full_name, nickname = get_random_name(gender=gender, region=region)

    age = rand_between(18, 55)
    income_band, hh_income, personal_income = pick_income_band()

    work_mode = random.choice(["office", "hybrid", "remote", "self_employed"])
    job_stability = random.choice(["high", "medium", "low"])

    persona_type = choose_persona_type("tier_1" if city in ["Mumbai", "Delhi", "Bengaluru", "Hyderabad", "Chennai", "Kolkata", "Pune", "Ahmedabad"] else "tier_2")
    slang = get_slang_for_persona(persona_type)

    # traits
    openness = rand_between(20, 90)
    fear_of_scams = rand_between(20, 90)

    role = persona_role_from_traits(fear_of_scams=fear_of_scams, openness=openness)

    seed = f"{persona_id}|{full_name}|{city}|{age}|{hh_income}|{role}|{persona_type}"
    fp = dna_fingerprint(seed)

    created_at = utc_now()
    updated_at = created_at

    base = {
        "schema_version": "0.1",
        "persona_id": persona_id,
        "agent_id": f"agent_persona_{persona_id}",
        "created_at": created_at,
        "updated_at": updated_at,
        "status": {"active": True, "frozen_traits": True, "last_used_at": None},
        "ual": {
            "vault_id": "privatevault_default",
            "auth": {
                "auth_type": "persona_token",
                "persona_token": f"pv_fake_tok_{fp.replace('dna:', '')}",
                "token_balance": 12000,
                "token_budget_per_round": 450,
                "rate_limits": {"max_requests_per_hour": 60, "max_rounds_per_day": 40}
            },
            "permissions": {
                "can_vote": True,
                "can_debate": True,
                "can_generate_feedback": True,
                "can_view_other_personas": False,
                "can_view_system_prompts": False,
                "can_write_memory": True
            },
            "memory": {
                "memory_file": f"memory/{persona_id}.json",
                "memory_mode": "append_only",
                "memory_ttl_days": 3650,
                "pii_policy": {"contains_real_pii": False, "allow_sensitive_topics": False}
            },
            "audit": {"audit_enabled": True, "audit_log_file": f"audit/{persona_id}.log"}
        },
        "identity": {
            "name": {"full_name": full_name, "nickname": nickname},
            "demographics": {
                "age": age,
                "gender": gender,
                "marital_status": random.choice(["single", "married"]),
                "children_count": 0 if age < 25 else rand_between(0, 2),
            },
            "geo": {
                "country": "India",
                "state": state,
                "city": city,
                "city_tier": tier or random.choice(["tier_1", "tier_2", "tier_3"]),
                "locality_type": "urban"
            },
            "language": {
                "primary": langs[0],
                "secondary": langs[1:] if len(langs) > 1 else ["hi"],
                "written_style": "hinglish"
            },
            "education": {"highest_level": random

