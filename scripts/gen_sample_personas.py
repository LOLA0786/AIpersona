from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from hashlib import sha256

from schemas.persona_schema_v0_1 import Persona


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def fingerprint(seed: str) -> str:
    return "dna:" + sha256(seed.encode("utf-8")).hexdigest()[:12]


def write_json(path: str, obj: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def build_persona(persona_id: str, full_name: str, city: str, state: str, tier: str, income: int) -> dict:
    created_at = datetime.now(timezone.utc)
    updated_at = created_at

    agent_id = f"agent_persona_{persona_id}"
    mem_file = f"memory/{persona_id}.json"

    seed = f"{persona_id}|{full_name}|{city}|{income}"
    dna_fp = fingerprint(seed)

    persona = {
        "schema_version": "0.1",
        "persona_id": persona_id,
        "agent_id": agent_id,
        "created_at": created_at,
        "updated_at": updated_at,
        "status": {"active": True, "frozen_traits": True, "last_used_at": None},
        "ual": {
            "vault_id": "privatevault_default",
            "auth": {
                "auth_type": "persona_token",
                "persona_token": f"pv_fake_tok_{dna_fp.replace('dna:', '')}",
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
                "memory_file": mem_file,
                "memory_mode": "append_only",
                "memory_ttl_days": 3650,
                "pii_policy": {"contains_real_pii": False, "allow_sensitive_topics": False}
            },
            "audit": {"audit_enabled": True, "audit_log_file": f"audit/{persona_id}.log"}
        },
        "identity": {
            "name": {"full_name": full_name, "nickname": full_name.split()[0]},
            "demographics": {"age": 27, "gender": "male", "marital_status": "single", "children_count": 0},
            "geo": {
                "country": "India",
                "state": state,
                "city": city,
                "city_tier": tier,
                "locality_type": "urban"
            },
            "language": {"primary": "en", "secondary": ["hi"], "written_style": "hinglish"},
            "education": {"highest_level": "bachelors", "field": "general"},
            "employment": {
                "occupation": "salaried",
                "industry": "services",
                "job_stability": "medium",
                "work_mode": "office"
            },
            "income": {
                "monthly_household_income_inr": income,
                "personal_income_inr": int(income * 0.75),
                "income_band": "mid",
                "primary_earner": True
            },
            "household": {
                "household_type": "nuclear",
                "dependents_count": 0,
                "decision_maker": "self",
                "financial_responsibility": "medium"
            }
        },
        "psychology": {
            "big_five": {"openness": 70, "conscientiousness": 55, "extraversion": 45, "agreeableness": 60, "neuroticism": 40},
            "india_specific_traits": {"trust_in_institutions": 60, "fear_of_scams": 50, "status_sensitivity": 55, "family_approval_sensitivity": 30, "deal_seeking": 50, "privacy_concern": 55},
            "decision_style": {"impulsiveness": 40, "risk_tolerance": 55, "need_for_social_proof": 50, "patience_for_friction": 55}
        },
        "behavior": {
            "commerce": {
                "online_purchase_frequency": "weekly",
                "preferred_marketplaces": ["amazon", "flipkart"],
                "returns_behavior": "moderate",
                "brand_loyalty": 45,
                "price_sensitivity": 50
            },
            "payments": {
                "preferred_payment_modes": ["upi", "card"],
                "cod_preference": 20,
                "credit_usage": "moderate",
                "emi_comfort": 50
            },
            "devices": {"phone_os": "android", "phone_tier": "midrange", "network": "4g", "data_pack_gb_per_day": 2.0},
            "content": {"primary_platforms": ["youtube", "instagram"], "ad_tolerance": 35, "influencer_susceptibility": 45}
        },
        "pains_and_goals": {
            "top_pains": ["hidden fees", "too much friction", "spam calls"],
            "top_goals": ["save time", "good value", "trusted brands"],
            "category_interest": {"fintech": 70, "electronics": 60, "fashion

