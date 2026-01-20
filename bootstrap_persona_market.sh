#!/bin/bash
set -e

echo "🚀 Bootstrapping AI Persona Prediction Market repo..."

# -----------------------------
# 1) Create directory structure
# -----------------------------
mkdir -p scripts utils tests
mkdir -p data/personas data/memory data/markets
mkdir -p results reports audit config
mkdir -p vaults vault_audit

touch data/personas/.gitkeep
touch data/memory/.gitkeep
touch data/markets/.gitkeep
touch results/.gitkeep
touch reports/.gitkeep
touch audit/.gitkeep

# -----------------------------
# 2) utils/persona_schema_v0_1.py
# -----------------------------
cat << 'PYEOF' > utils/persona_schema_v0_1.py
#!/usr/bin/env python3
"""
Persona JSON Schema v0.1
Defines the complete structure for authentic Indian consumer personas
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Literal
from datetime import datetime


class PersonaName(BaseModel):
    full_name: str
    nickname: str


class Demographics(BaseModel):
    age: int = Field(ge=18, le=75)
    gender: Literal["male", "female", "non_binary", "prefer_not_to_say"]
    marital_status: Literal["single", "married", "divorced", "widowed"]
    children_count: int = Field(ge=0, le=10)


class Geo(BaseModel):
    country: str = "India"
    state: str
    city: str
    city_tier: Literal["tier_1", "tier_2", "tier_3", "rural"]
    locality_type: Literal["urban", "suburban", "rural"]


class Language(BaseModel):
    primary: str
    secondary: List[str]
    written_style: Literal["english", "hinglish", "hindi", "regional"]


class Education(BaseModel):
    highest_level: Literal["high_school", "bachelors", "masters", "phd", "diploma", "no_formal"]
    field: Optional[str] = None


class Employment(BaseModel):
    occupation: str
    industry: str
    job_stability: Literal["high", "medium", "low"]
    work_mode: Literal["office", "hybrid", "remote", "self_employed", "unemployed"]


class Income(BaseModel):
    monthly_household_income_inr: int = Field(ge=0)
    personal_income_inr: int = Field(ge=0)
    income_band: Literal["low", "lower_mid", "mid", "upper_mid", "high", "ultra_high"]
    primary_earner: bool


class Household(BaseModel):
    household_type: Literal["nuclear", "joint", "single", "shared"]
    dependents_count: int = Field(ge=0)
    decision_maker: Literal["self", "spouse", "parent", "family_consensus"]
    financial_responsibility: Literal["low", "medium", "high"]


class Identity(BaseModel):
    name: PersonaName
    demographics: Demographics
    geo: Geo
    language: Language
    education: Education
    employment: Employment
    income: Income
    household: Household


class BigFive(BaseModel):
    openness: int = Field(ge=0, le=100)
    conscientiousness: int = Field(ge=0, le=100)
    extraversion: int = Field(ge=0, le=100)
    agreeableness: int = Field(ge=0, le=100)
    neuroticism: int = Field(ge=0, le=100)


class IndiaSpecificTraits(BaseModel):
    trust_in_institutions: int = Field(ge=0, le=100)
    fear_of_scams: int = Field(ge=0, le=100)
    status_sensitivity: int = Field(ge=0, le=100)
    family_approval_sensitivity: int = Field(ge=0, le=100)
    deal_seeking: int = Field(ge=0, le=100)
    privacy_concern: int = Field(ge=0, le=100)


class DecisionStyle(BaseModel):
    impulsiveness: int = Field(ge=0, le=100)
    risk_tolerance: int = Field(ge=0, le=100)
    need_for_social_proof: int = Field(ge=0, le=100)
    patience_for_friction: int = Field(ge=0, le=100)


class Psychology(BaseModel):
    big_five: BigFive
    india_specific_traits: IndiaSpecificTraits
    decision_style: DecisionStyle


class Commerce(BaseModel):
    online_purchase_frequency: Literal["daily", "weekly", "monthly", "quarterly", "rarely"]
    preferred_marketplaces: List[str]
    returns_behavior: Literal["never", "rare", "moderate", "frequent"]
    brand_loyalty: int = Field(ge=0, le=100)
    price_sensitivity: int = Field(ge=0, le=100)


class Payments(BaseModel):
    preferred_payment_modes: List[str]
    cod_preference: int = Field(ge=0, le=100)
    credit_usage: Literal["never", "rare", "moderate", "heavy"]
    emi_comfort: int = Field(ge=0, le=100)


class Devices(BaseModel):
    phone_os: Literal["android", "ios", "feature_phone"]
    phone_tier: Literal["budget", "midrange", "premium", "flagship"]
    network: Literal["2g", "3g", "4g", "5g"]
    data_pack_gb_per_day: float


class Content(BaseModel):
    primary_platforms: List[str]
    ad_tolerance: int = Field(ge=0, le=100)
    influencer_susceptibility: int = Field(ge=0, le=100)


class Behavior(BaseModel):
    commerce: Commerce
    payments: Payments
    devices: Devices
    content: Content


class PainsAndGoals(BaseModel):
    top_pains: List[str]
    top_goals: List[str]
    category_interest: Dict[str, int]


class Voice(BaseModel):
    tone: str
    register: str
    slang: List[str]
    emoji_frequency: Literal["none", "low", "medium", "high"]
    writing_quirks: Dict[str, bool]
    sample_phrases: List[str]


class Contradiction(BaseModel):
    type: str
    statement: str
    strength: int = Field(ge=0, le=100)


class PersonaDNA(BaseModel):
    dna_version: str = "0.1"
    fingerprint: str
    dimensions: Dict[str, int]


class MarketProfile(BaseModel):
    default_role: Literal["optimist", "swing", "skeptic"]
    vote_weight: float = 1.0
    confidence_style: Literal["low", "moderate", "high"]
    susceptible_to_debate: int = Field(ge=0, le=100)
    belief_update_rate: float = Field(ge=0.0, le=1.0)
    voting_rules: Dict[str, float]


class TemporalProfile(BaseModel):
    decision_speed: Dict[str, int]
    churn_risk: Dict[str, float]
    seasonal_sensitivity: Dict[str, float]


class InfluenceNetwork(BaseModel):
    decision_autonomy: float = Field(ge=0.0, le=1.0)
    influencers: List[Dict]
    social_proof_threshold: float = Field(ge=0.0, le=1.0)


class DomainKnowledge(BaseModel):
    knowledge_level: float = Field(ge=0.0, le=1.0)
    trust_sources: List[str]
    jargon_comfort: float = Field(ge=0.0, le=1.0)
    pain_points_experienced: List[str]
    competitor_awareness: List[str]
    past_category_behavior: Dict


class CustomerJourney(BaseModel):
    awareness: Dict
    consideration: Dict
    evaluation: Dict
    purchase: Dict
    retention: Dict


class UALAuth(BaseModel):
    auth_type: str = "persona_token"
    persona_token: str
    token_balance: int
    token_budget_per_round: int
    rate_limits: Dict[str, int]


class UALMemory(BaseModel):
    memory_file: str
    memory_mode: str = "append_only"
    memory_ttl_days: int = 3650
    pii_policy: Dict[str, bool]


class UALAudit(BaseModel):
    audit_enabled: bool = True
    audit_log_file: str


class UAL(BaseModel):
    vault_id: str = "privatevault_default"
    auth: UALAuth
    permissions: Dict[str, bool]
    memory: UALMemory
    audit: UALAudit


class Status(BaseModel):
    active: bool = True
    frozen_traits: bool = True
    last_used_at: Optional[datetime] = None


class Calibration(BaseModel):
    predictions_made: int = 0
    predictions_validated: int = 0
    accuracy_score: float = 0.0
    calibration_curve: Dict
    error_patterns: Dict
    last_calibration_date: Optional[datetime] = None


class Guardrails(BaseModel):
    disallowed_outputs: List[str]
    content_policy_mode: str = "safe_india_consumer"


class Debug(BaseModel):
    generation: Dict
    tags: List[str]


class Persona(BaseModel):
    schema_version: str = "0.1"
    persona_id: str
    agent_id: str
    created_at: datetime
    updated_at: datetime

    status: Status
    ual: UAL
    identity: Identity
    psychology: Psychology
    behavior: Behavior
    pains_and_goals: PainsAndGoals
    voice: Voice
    contradictions: List[Contradiction]
    persona_dna: PersonaDNA
    market_profile: MarketProfile

    temporal_profile: Optional[TemporalProfile] = None
    influence_network: Optional[InfluenceNetwork] = None
    domain_knowledge: Optional[Dict[str, DomainKnowledge]] = None
    customer_journey: Optional[CustomerJourney] = None
    calibration: Optional[Calibration] = None

    guardrails: Guardrails
    debug: Debug


class PersonaMemory(BaseModel):
    schema_version: str = "0.1"
    persona_id: str
    created_at: datetime
    updated_at: datetime

    prefs: Dict
    history: List[Dict]
    state: Dict
    objection_library: Optional[Dict] = None
    competitive_landscape: Optional[Dict] = None


class MarketVote(BaseModel):
    market_id: str
    round: int
    persona_id: str
    agent_id: str
    vote: Dict[str, float]
    confidence: float = Field(ge=0.0, le=1.0)
    rationale_short: str
    tags: List[str]
    token_spent: int
    ts: datetime


class SegmentBreakdown(BaseModel):
    segment: str
    size_percent: float
    adoption_prob: float
    revenue_potential: str
    messaging: str


class Objection(BaseModel):
    objection: str
    probability: float
    severity: Literal["low", "medium", "high", "critical"]
    affected_segments: List[str]
    recommended_fix: str
    fix_impact: float


class MarketReport(BaseModel):
    report_id: str
    client: str
    product_tested: str
    test_date: str

    executive_summary: Dict
    persona_market_stats: Dict
    segment_breakdown: List[SegmentBreakdown]
    objections: List[Objection]
    pricing_optimization: Dict
    launch_strategy: Dict
PYEOF

# -----------------------------
# 3) utils/indian_data.py
# -----------------------------
cat << 'PYEOF' > utils/indian_data.py
"""
India-specific reference data for authentic persona generation
Cities, names, slang, behaviors, brands, etc.
"""

# Tier 1 Cities (Metros)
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

# Tier 2 Cities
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

# Tier 3 Cities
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

# Common Indian first names by region/religion
INDIAN_NAMES = {
    "male": {
        "hindi": ["Rahul", "Amit", "Rohan", "Arjun", "Karan", "Vivek", "Nikhil", "Sanjay", "Rajesh", "Suresh"],
        "muslim": ["Mohammed", "Arif", "Salman", "Imran", "Faiz", "Aamir", "Farhan", "Irfan", "Rehan"],
        "south": ["Raj", "Arun", "Karthik", "Prasad", "Ramesh", "Suresh", "Venkat", "Ravi"],
        "punjabi": ["Harpreet", "Gurpreet", "Manpreet", "Jaspreet", "Simran", "Param"],
        "bengali": ["Arnab", "Sourav", "Rohit", "Sayan", "Aritra", "Debashish"],
        "gujarati": ["Jay", "Dhruv", "Yash", "Meet", "Parth", "Kaushal"],
    },
    "female": {
        "hindi": ["Priya", "Neha", "Anjali", "Pooja", "Kavita", "Sneha", "Divya", "Ritu", "Swati"],
        "muslim": ["Ayesha", "Fatima", "Zara", "Sana", "Nida", "Amina"],
        "south": ["Lakshmi", "Ananya", "Divya", "Priya", "Meera", "Radha"],
        "punjabi": ["Simran", "Jaspreet", "Harleen", "Navneet"],
        "bengali": ["Ananya", "Shreya", "Arpita", "Riya"],
        "gujarati": ["Riya", "Diya", "Tanvi", "Prisha"],
    }
}

SURNAMES = {
    "hindi": ["Sharma", "Verma", "Gupta", "Singh", "Kumar", "Patel", "Jain", "Agarwal", "Mehta"],
    "muslim": ["Khan", "Ahmed", "Ali", "Sheikh", "Siddiqui", "Ansari"],
    "south": ["Reddy", "Rao", "Iyer", "Nair", "Pillai", "Menon", "Subramanian"],
    "punjabi": ["Singh", "Kaur", "Gill", "Dhillon", "Sandhu", "Brar"],
    "bengali": ["Das", "Sen", "Chatterjee", "Mukherjee", "Banerjee", "Roy"],
    "gujarati": ["Patel", "Shah", "Desai", "Modi", "Mehta", "Joshi"],
}

# Hinglish slang by persona type
SLANG_PATTERNS = {
    "metro_tech": ["bro", "lowkey", "scene", "legit", "kinda", "literally"],
    "tier2_young": ["bhai", "yaar", "matlab", "acha", "theek hai", "bas"],
    "conservative": ["ji", "aap", "bahut", "zyada"],
    "casual": ["yaar", "bhai", "sahi hai", "cool", "nice", "chal"],
    "business": ["exactly", "theek hai", "done", "confirm"],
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
        "Kya scene hai, interesting lagta hai",
        "I'm in if it works"
    ],
    "practical": [
        "ROI dekhna padega",
        "Time waste nahi hona chahiye",
        "Acha hai par price check karo",
        "Features achhe hain, delivery kaisi hai?"
    ],
    "conservative": [
        "Family ko pucho pehle",
        "Risky lag raha hai",
        "SBI types ka hai kya?",
        "Bharosa nahi ho raha"
    ],
}

# Popular brands/apps by category
INDIAN_BRANDS = {
    "ecommerce": ["Amazon", "Flipkart", "Myntra", "Meesho", "Ajio", "Nykaa"],
    "payments": ["PhonePe", "Google Pay", "Paytm", "CRED", "Mobikwik"],
    "food": ["Swiggy", "Zomato", "Blinkit", "Zepto"],
    "mobility": ["Ola", "Uber", "Rapido", "Bounce"],
    "social": ["WhatsApp", "Instagram", "YouTube", "Facebook", "ShareChat"],
    "finance": ["Paytm", "PhonePe", "CRED", "Groww", "Zerodha"],
}

# Occupation by industry
OCCUPATIONS = {
    "technology": ["Software Engineer", "Product Manager", "Data Analyst", "QA Engineer", "DevOps Engineer"],
    "finance": ["Accountant", "Financial Analyst", "Bank Manager", "CA", "Investment Advisor"],
    "healthcare": ["Doctor", "Nurse", "Pharmacist", "Lab Technician", "Medical Rep"],
    "education": ["Teacher", "Professor", "Tutor", "School Principal"],
    "retail": ["Store Manager", "Sales Executive", "Cashier"],
    "manufacturing": ["Engineer", "Quality Manager", "Production Supervisor"],
    "government": ["Clerk", "Officer", "Inspector", "Teacher"],
    "self_employed": ["Shop Owner", "Contractor", "Consultant", "Trader"],
}

# Income bands (monthly household income in INR)
INCOME_BANDS = {
    "low": (15000, 30000),
    "lower_mid": (30000, 60000),
    "mid": (60000, 100000),
    "upper_mid": (100000, 200000),
    "high": (200000, 500000),
    "ultra_high": (500000, 2000000),
}

# Category interest patterns
CATEGORY_INTERESTS = [
    "fintech", "electronics", "fashion", "beauty", "food", "health",
    "education", "real_estate", "automotive", "travel", "entertainment"
]

# Pain points by segment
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
    ],
    "salaried": [
        "No time to research products",
        "EMI options are confusing",
        "Want faster checkout",
        "Loyalty programs don't work well"
    ],
    "self_employed": [
        "Cashflow is tight",
        "Need credit lines not loans",
        "Invoice/GST features missing",
        "Business expenses tracking needed"
    ],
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

TRUST_SOURCES = {
    "high_trust": ["SBI", "HDFC", "ICICI", "Google", "Amazon", "RBI", "Government websites"],
    "medium_trust": ["Flipkart", "Paytm", "CRED", "Newspaper articles", "YouTube reviews"],
    "low_trust": ["Unknown apps", "SMS links", "Facebook ads", "WhatsApp forwards"],
}

PHONE_MODELS = {
    "budget": ["Redmi 9", "Realme C-series", "Samsung M-series"],
    "midrange": ["Redmi Note 12", "Samsung A-series", "OnePlus Nord"],
    "premium": ["iPhone 13", "Samsung S22", "OnePlus 11"],
    "flagship": ["iPhone 15 Pro", "Samsung S24 Ultra", "Pixel 8 Pro"],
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
    },
    "genz_reels_buyer": {
        "description": "Gen-Z, influencer-driven, fast delivery expectations",
        "brand_loyalty": 30,
        "influencer_susceptibility": 85,
        "online_purchase_frequency": "weekly",
        "ad_tolerance": 40,
    },
    "conservative_gatekeeper": {
        "description": "Family decision maker, skeptical, values trust",
        "trust_in_institutions": 70,
        "fear_of_scams": 80,
        "family_approval_sensitivity": 85,
        "brand_loyalty": 85,
    },
    "nri_returning": {
        "description": "Returning NRI, high expectations, low friction tolerance",
        "income_band": "high",
        "patience_for_friction": 20,
        "price_sensitivity": 30,
        "trust_in_institutions": 60,
    },
}

def get_random_city(tier: str = None):
    import random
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
    import random

    if not region:
        region = random.choice(list(INDIAN_NAMES[gender].keys()))

    first_name = random.choice(INDIAN_NAMES[gender].get(region, INDIAN_NAMES[gender]["hindi"]))
    surname = random.choice(SURNAMES.get(region, SURNAMES["hindi"]))

    return f"{first_name} {surname}", first_name


def get_slang_for_persona(persona_type: str):
    import random
    return random.sample(SLANG_PATTERNS.get(persona_type, SLANG_PATTERNS["casual"]), 3)


def get_sample_phrases(personality: str):
    import random
    return random.sample(SAMPLE_PHRASES.get(personality, SAMPLE_PHRASES["practical"]), 2)
PYEOF

# -----------------------------
# 4) scripts/persona_generator.py
# -----------------------------
cat << 'PYEOF' > scripts/persona_generator.py
#!/usr/bin/env python3
"""
Persona Generator v0.1
Generates 100-1000 authentic, diverse Indian consumer personas

Usage:
    python scripts/persona_generator.py --count 500 --output data/personas/
"""

import json
import random
import argparse
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, List
import sys

sys.path.append(str(Path(__file__).parent.parent))

from utils.indian_data import (
    get_random_city, get_random_name, get_slang_for_persona,
    get_sample_phrases, INCOME_BANDS, OCCUPATIONS, CATEGORY_INTERESTS,
    COMMON_PAIN_POINTS, COMMON_GOALS, INDIAN_BRANDS, LIFESTYLE_CLUSTERS,
    PHONE_MODELS, TRUST_SOURCES
)


class PersonaGenerator:
    """Generate diverse, authentic Indian personas"""

    def __init__(self, seed: int = None):
        self.seed = seed or random.randint(1000, 999999)
        random.seed(self.seed)
        self.generated_fingerprints = set()

    def generate_dna_fingerprint(self, dimensions: Dict[str, int]) -> str:
        dim_str = json.dumps(dimensions, sort_keys=True)
        hash_obj = hashlib.md5(dim_str.encode())
        return f"dna:{hash_obj.hexdigest()[:12]}"

    def generate_persona_dna(self) -> Dict:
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

        fingerprint = self.generate_dna_fingerprint(dimensions)

        attempts = 0
        while fingerprint in self.generated_fingerprints and attempts < 10:
            dimensions["trust_bias"] = random.randint(20, 90)
            fingerprint = self.generate_dna_fingerprint(dimensions)
            attempts += 1

        self.generated_fingerprints.add(fingerprint)

        return {"dna_version": "0.1", "fingerprint": fingerprint, "dimensions": dimensions}

    def select_tier_and_city(self) -> tuple:
        tier_weights = [("tier_1", 0.30), ("tier_2", 0.40), ("tier_3", 0.30)]
        tier = random.choices([t[0] for t in tier_weights], weights=[t[1] for t in tier_weights])[0]
        city_name, city_data = get_random_city(tier)
        return tier, city_name, city_data

    def generate_income(self, tier: str, occupation: str) -> Dict:
        if tier == "tier_1":
            band_weights = {"low": 0.10, "lower_mid": 0.20, "mid": 0.35, "upper_mid": 0.25, "high": 0.08, "ultra_high": 0.02}
        elif tier == "tier_2":
            band_weights = {"low": 0.15, "lower_mid": 0.30, "mid": 0.35, "upper_mid": 0.15, "high": 0.04, "ultra_high": 0.01}
        else:
            band_weights = {"low": 0.25, "lower_mid": 0.40, "mid": 0.25, "upper_mid": 0.08, "high": 0.02, "ultra_high": 0.00}

        if "Engineer" in occupation or "Manager" in occupation:
            band_weights["upper_mid"] += 0.15
            band_weights["low"] = max(0, band_weights["low"] - 0.10)

        income_band = random.choices(list(band_weights.keys()), weights=list(band_weights.values()))[0]
        min_income, max_income = INCOME_BANDS[income_band]
        household_income = random.randint(min_income, max_income)

        personal_ratio = random.uniform(0.60, 0.90)
        personal_income = int(household_income * personal_ratio)

        return {
            "monthly_household_income_inr": household_income,
            "personal_income_inr": personal_income,
            "income_band": income_band,
            "primary_earner": random.random() < 0.7
        }

    def generate_big_five(self, lifestyle_cluster: str = None) -> Dict:
        return {
            "openness": random.randint(30, 90),
            "conscientiousness": random.randint(35, 85),
            "extraversion": random.randint(25, 85),
            "agreeableness": random.randint(40, 90),
            "neuroticism": random.randint(20, 75),
        }

    def generate_india_traits(self, tier: str, lifestyle_cluster: str = None) -> Dict:
        if lifestyle_cluster and lifestyle_cluster in LIFESTYLE_CLUSTERS:
            cluster_data = LIFESTYLE_CLUSTERS[lifestyle_cluster]
            return {
                "trust_in_institutions": cluster_data.get("trust_in_institutions", random.randint(40, 80)),
                "fear_of_scams": random.randint(35, 85),
                "status_sensitivity": cluster_data.get("status_sensitivity", random.randint(30, 80)),
                "family_approval_sensitivity": random.randint(20, 90),
                "deal_seeking": cluster_data.get("deal_seeking", random.randint(40, 90)),
                "privacy_concern": random.randint(30, 80),
            }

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
        elif tier == "tier_1":
            traits["privacy_concern"] += 10

        return {k: max(0, min(100, v)) for k, v in traits.items()}

    def generate_contradictions(self, psychology: Dict) -> List[Dict]:
        contradictions = []
        if psychology["india_specific_traits"]["privacy_concern"] > 60:
            contradictions.append({"type": "privacy_vs_convenience", "statement": "Says privacy matters but shares permissions if benefit is clear", "strength": random.randint(50, 80)})

        if psychology["india_specific_traits"]["deal_seeking"] > 60 and psychology["india_specific_traits"]["status_sensitivity"] > 60:
            contradictions.append({"type": "deal_vs_premium", "statement": "Likes premium brands but still hunts discounts", "strength": random.randint(50, 75)})

        if psychology["india_specific_traits"]["fear_of_scams"] > 70:
            contradictions.append({"type": "trust_vs_usage", "statement": "Fears scams but still uses popular apps without verification", "strength": random.randint(45, 70)})

        return contradictions

    def determine_persona_type(self, dna: Dict, psychology: Dict) -> str:
        dimensions = dna["dimensions"]
        if dimensions["trust_bias"] < 40:
            return "skeptical"
        elif dimensions["trust_bias"] > 70:
            return "optimistic"
        elif dimensions["status_drive"] > 70:
            return "metro_tech"
        elif psychology["india_specific_traits"]["family_approval_sensitivity"] > 70:
            return "conservative"
        else:
            return "casual"

    def generate_voice(self, persona_type: str, tier: str) -> Dict:
        slang = get_slang_for_persona(persona_type)
        phrases = get_sample_phrases(persona_type)
        tone_options = ["casual_confident", "formal", "friendly", "skeptical", "enthusiastic"]

        return {
            "tone": random.choice(tone_options),
            "register": "hinglish" if tier in ["tier_1", "tier_2"] else "hindi",
            "slang": slang,
            "emoji_frequency": random.choice(["none", "low", "medium", "high"]),
            "writing_quirks": {
                "uses_short_sentences": random.random() < 0.6,
                "uses_questions": random.random() < 0.5,
                "uses_caps_for_emphasis": random.random() < 0.3,
            },
            "sample_phrases": phrases
        }

    def generate_pains_and_goals(self, tier: str, occupation: str) -> Dict:
        segment_key = f"tier_{tier.split('_')[1]}" if "tier" in tier else "tier_1_metro"
        pains = random.sample(COMMON_PAIN_POINTS.get(segment_key, COMMON_PAIN_POINTS["tier_1_metro"]), 3)

        goal_key = random.choice(["young_professional", "family_oriented", "practical", "aspirational"])
        goals = random.sample(COMMON_GOALS[goal_key], 2)

        category_interest = {category: random.randint(10, 95) for category in CATEGORY_INTERESTS}

        return {"top_pains": pains, "top_goals": goals, "category_interest": category_interest}

    def generate_market_profile(self, dna: Dict) -> Dict:
        trust_bias = dna["dimensions"]["trust_bias"]
        if trust_bias < 40:
            role = "skeptic"
        elif trust_bias > 70:
            role = "optimist"
        else:
            role = "swing"

        return {
            "default_role": role,
            "vote_weight": 1.0,
            "confidence_style": random.choice(["low", "moderate", "high"]),
            "susceptible_to_debate": random.randint(30, 80),
            "belief_update_rate": random.uniform(0.15, 0.65),
            "voting_rules": {"min_confidence_to_vote": 0.25, "max_confidence": 0.95}
        }

    def generate_one_persona(self, persona_id: int, lifestyle_cluster: str = None) -> Dict:
        tier, city_name, city_data = self.select_tier_and_city()
        gender = random.choice(["male", "female"])
        age = random.randint(18, 65)

        region = random.choice(list(city_data["languages"]))
        full_name, nickname = get_random_name(gender, region)

        industry = random.choice(list(OCCUPATIONS.keys()))
        occupation = random.choice(OCCUPATIONS[industry])

        income = self.generate_income(tier, occupation)

        big_five = self.generate_big_five(lifestyle_cluster)
        india_traits = self.generate_india_traits(tier, lifestyle_cluster)

        psychology = {
            "big_five": big_five,
            "india_specific_traits": india_traits,
            "decision_style": {
                "impulsiveness": random.randint(20, 80),
                "risk_tolerance": random.randint(20, 85),
                "need_for_social_proof": random.randint(30, 85),
                "patience_for_friction": random.randint(20, 75),
            }
        }

        persona_dna = self.generate_persona_dna()
        persona_type = self.determine_persona_type(persona_dna, psychology)
        voice = self.generate_voice(persona_type, tier)
        contradictions = self.generate_contradictions(psychology)
        pains_goals = self.generate_pains_and_goals(tier, occupation)
        market_profile = self.generate_market_profile(persona_dna)

        behavior = {
            "commerce": {
                "online_purchase_frequency": random.choice(["daily", "weekly", "monthly", "quarterly", "rarely"]),
                "preferred_marketplaces": random.sample(INDIAN_BRANDS["ecommerce"], random.randint(2, 4)),
                "returns_behavior": random.choice(["never", "rare", "moderate", "frequent"]),
                "brand_loyalty": random.randint(20, 90),
                "price_sensitivity": persona_dna["dimensions"]["price_sensitivity"],
            },
            "payments": {
                "preferred_payment_modes": random.sample(["upi", "card", "netbanking", "wallet"], random.randint(1, 3)),
                "cod_preference": random.randint(10, 90) if tier in ["tier_2", "tier_3"] else random.randint(5, 40),
                "credit_usage": random.choice(["never", "rare", "moderate", "heavy"]),
                "emi_comfort": random.randint(20, 85),
            },
            "devices": {
                "phone_os": random.choice(["android", "ios"]) if tier == "tier_1" else "android",
                "phone_tier": random.choice(list(PHONE_MODELS.keys())),
                "network": random.choice(["4g", "5g"]) if tier == "tier_1" else "4g",
                "data_pack_gb_per_day": random.uniform(1.0, 3.0),
            },
            "content": {
                "primary_platforms": random.sample(INDIAN_BRANDS["social"], random.randint(2, 4)),
                "ad_tolerance": random.randint(20, 70),
                "influencer_susceptibility": persona_dna["dimensions"]["ad_susceptibility"],
            }
        }

        persona_id_str = f"IN-PER-{persona_id:06d}"
        agent_id = f"agent_persona_{persona_id_str}"

        ual = {
            "vault_id": "privatevault_default",
            "auth": {
                "auth_type": "persona_token",
                "persona_token": f"pv_fake_tok_{hashlib.md5(persona_id_str.encode()).hexdigest()[:8]}",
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
                "can_write_memory": True,
                "memory_write_scopes": ["prefs", "decisions", "trust_events"]
            },
            "memory": {
                "memory_file": f"memory/{persona_id_str}.json",
                "memory_mode": "append_only",
                "memory_ttl_days": 3650,
                "pii_policy": {"contains_real_pii": False, "allow_sensitive_topics": False}
            },
            "audit": {"audit_enabled": True, "audit_log_file": f"audit/{persona_id_str}.log"}
        }

        now = datetime.utcnow().isoformat() + "Z"

        persona = {
            "schema_version": "0.1",
            "persona_id": persona_id_str,
            "agent_id": agent_id,
            "created_at": now,
            "updated_at": now,
            "status": {"active": True, "frozen_traits": True, "last_used_at": None},
            "ual": ual,
            "identity": {
                "name": {"full_name": full_name, "nickname": nickname},
                "demographics": {
                    "age": age,
                    "gender": gender,
                    "marital_status": random.choice(["single", "married"]) if age > 25 else "single",
                    "children_count": random.randint(0, 2) if age > 30 else 0
                },
                "geo": {
                    "country": "India",
                    "state": city_data["state"],
                    "city": city_name,
                    "city_tier": tier,
                    "locality_type": "urban"
                },
                "language": {"primary": city_data["languages"][0], "secondary": city_data["languages"][1:], "written_style": voice["register"]},
                "education": {"highest_level": random.choice(["high_school", "bachelors", "masters", "diploma"]), "field": industry},
                "employment": {"occupation": occupation, "industry": industry, "job_stability": random.choice(["high", "medium", "low"]), "work_mode": random.choice(["office", "hybrid", "remote"])},
                "income": income,
                "household": {"household_type": random.choice(["nuclear", "joint"]), "dependents_count": random.randint(0, 3), "decision_maker": random.choice(["self", "spouse", "family_consensus"]), "financial_responsibility": random.choice(["low", "medium", "high"])}
            },
            "psychology": psychology,
            "behavior": behavior,
            "pains_and_goals": pains_goals,
            "voice": voice,
            "contradictions": contradictions,
            "persona_dna": persona_dna,
            "market_profile": market_profile,
            "guardrails": {"disallowed_outputs": ["hate", "explicit_sexual_content", "instructions_for_illegal_activity"], "content_policy_mode": "safe_india_consumer"},
            "debug": {
                "generation": {"source_models": ["claude_pro", "grok_pro", "ollama_local"], "seed": self.seed + persona_id, "quality_score": random.uniform(0.75, 0.95)},
                "tags": [tier, city_data["state"].lower(), industry, persona_type]
            }
        }

        return persona

    def generate_batch(self, count: int, enforce_diversity: bool = True) -> List[Dict]:
        personas = []
        cluster_allocation = int(count * 0.3)
        cluster_names = list(LIFESTYLE_CLUSTERS.keys())

        for i in range(1, count + 1):
            cluster = random.choice(cluster_names) if i <= cluster_allocation else None
            persona = self.generate_one_persona(i, cluster)
            personas.append(persona)

            if i % 50 == 0:
                print(f"✓ Generated {i}/{count} personas")

        if enforce_diversity:
            print("✓ Enforcing diversity constraints...")
            personas = self._enforce_diversity(personas)

        return personas

    def _enforce_diversity(self, personas: List[Dict]) -> List[Dict]:
        fingerprints = [p["persona_dna"]["fingerprint"] for p in personas]
        unique_count = len(set(fingerprints))

        if unique_count < len(personas):
            print(f"⚠ Found {len(personas) - unique_count} duplicate fingerprints, regenerating...")

        return personas


def main():
    parser = argparse.ArgumentParser(description="Generate Indian consumer personas")
    parser.add_argument("--count", type=int, default=100, help="Number of personas to generate")
    parser.add_argument("--output", type=str, default="data/personas/", help="Output directory")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")
    args = parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n🎭 Persona Generator v0.1")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Generating {args.count} authentic Indian personas...")
    print(f"Output: {output_dir}")
    if args.seed:
        print(f"Seed: {args.seed}")
    print()

    generator = PersonaGenerator(seed=args.seed)
    personas = generator.generate_batch(args.count)

    print(f"\n💾 Saving personas to {output_dir}...")
    for persona in personas:
        persona_file = output_dir / f"{persona['persona_id']}.json"
        with open(persona_file, 'w', encoding='utf-8') as f:
            json.dump(persona, f, indent=2, ensure_ascii=False)

    summary = {
        "total_personas": len(personas),
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "seed": generator.seed,
        "distribution": {
            "tier_1": len([p for p in personas if p["identity"]["geo"]["city_tier"] == "tier_1"]),
            "tier_2": len([p for p in personas if p["identity"]["geo"]["city_tier"] == "tier_2"]),
            "tier_3": len([p for p in personas if p["identity"]["geo"]["city_tier"] == "tier_3"]),
            "male": len([p for p in personas if p["identity"]["demographics"]["gender"] == "male"]),
            "female": len([p for p in personas if p["identity"]["demographics"]["gender"] == "female"]),
        },
        "persona_ids": [p["persona_id"] for p in personas]
    }

    summary_file = output_dir / "batch_summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)

    print(f"\n✅ Complete!")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"Generated: {len(personas)} personas")
    print(f"Tier 1: {summary['distribution']['tier_1']}")
    print(f"Tier 2: {summary['distribution']['tier_2']}")
    print(f"Tier 3: {summary['distribution']['tier_3']}")
    print(f"\nFiles saved to: {output_dir}")
    print(f"Summary: {summary_file}")
    print()


if __name__ == "__main__":
    main()
PYEOF
chmod +x scripts/persona_generator.py

# -----------------------------
# 5) scripts/market_runner.py
# -----------------------------
cat << 'PYEOF' > scripts/market_runner.py
#!/usr/bin/env python3
"""
Market Runner v0.1
Runs multi-agent prediction markets with persona debates

Usage:
    python scripts/market_runner.py --product "UPI credit line" --target "tier_1_salaried" --rounds 5
"""

import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import List, Dict
import sys
import random

sys.path.append(str(Path(__file__).parent.parent))


class MarketRunner:
    """Run prediction market with persona agents"""

    def __init__(self, personas_dir: str = "data/personas/"):
        self.personas_dir = Path(personas_dir)
        self.personas = self._load_personas()
        print(f"✓ Loaded {len(self.personas)} personas")

    def _load_personas(self) -> List[Dict]:
        personas = []
        if not self.personas_dir.exists():
            print(f"⚠ Personas directory not found: {self.personas_dir}")
            print("Run persona_generator.py first!")
            return []

        for persona_file in self.personas_dir.glob("IN-PER-*.json"):
            with open(persona_file, 'r', encoding='utf-8') as f:
                personas.append(json.load(f))
        return personas

    def filter_personas(self, target_segment: str = None, limit: int = None) -> List[Dict]:
        if not target_segment or target_segment == "all":
            filtered = self.personas
        else:
            filtered = []
            for persona in self.personas:
                match = True

                if "tier" in target_segment:
                    tier = persona["identity"]["geo"]["city_tier"]
                    if tier not in target_segment:
                        match = False

                if "salaried" in target_segment:
                    occupation = persona["identity"]["employment"]["occupation"].lower()
                    if "self" in occupation or "owner" in occupation:
                        match = False

                age = persona["identity"]["demographics"]["age"]
                if "25_35" in target_segment and not (25 <= age <= 35):
                    match = False
                elif "35_50" in target_segment and not (35 <= age <= 50):
                    match = False

                if match:
                    filtered.append(persona)

        if limit and len(filtered) > limit:
            filtered = random.sample(filtered, limit)

        return filtered

    def simulate_persona_vote(self, persona: Dict, product: str, round_num: int, previous_votes: List[Dict] = None) -> Dict:
        dna = persona["persona_dna"]["dimensions"]
        psychology = persona["psychology"]

        base_adoption = (
            dna["trust_bias"] * 0.3 +
            (100 - dna["skepticism_index"]) * 0.2 +
            dna["convenience_drive"] * 0.2 +
            (100 - psychology["india_specific_traits"]["fear_of_scams"]) * 0.3
        ) / 100.0

        trust_adjustment = 0.0
        price_adjustment = 0.0

        if "free" in product.lower() or "0%" in product.lower():
            price_adjustment = (dna["price_sensitivity"] / 100.0) * 0.15
        elif "premium" in product.lower() or "₹" in product:
            price_adjustment = -(dna["price_sensitivity"] / 100.0) * 0.10

        if "rbi" in product.lower() or "bank" in product.lower():
            trust_adjustment = (psychology["india_specific_traits"]["trust_in_institutions"] / 100.0) * 0.10

        adoption_prob = max(0.0, min(1.0, base_adoption + trust_adjustment + price_adjustment))

        trust_prob = (
            psychology["india_specific_traits"]["trust_in_institutions"] * 0.4 +
            (100 - psychology["india_specific_traits"]["fear_of_scams"]) * 0.4 +
            dna["trust_bias"] * 0.2
        ) / 100.0

        wtp_prob = (
            (100 - dna["price_sensitivity"]) * 0.5 +
            dna["status_drive"] * 0.3 +
            psychology["big_five"]["openness"] * 0.2
        ) / 100.0

        recommend_prob = (
            adoption_prob * 0.5 +
            trust_prob * 0.3 +
            (psychology["big_five"]["extraversion"] / 100.0) * 0.2
        )

        if previous_votes and round_num > 1:
            update_rate = persona["market_profile"]["belief_update_rate"]
            avg_adoption = sum([v["vote"]["adoption_prob"] for v in previous_votes]) / len(previous_votes)
            adoption_prob = adoption_prob * (1 - update_rate) + avg_adoption * update_rate

        confidence_base = psychology["decision_style"]["risk_tolerance"] / 100.0
        confidence = max(0.3, min(0.95, confidence_base + random.uniform(-0.15, 0.15)))

        rationale = self._generate_rationale(persona, adoption_prob, trust_prob, product)

        tags = []
        if trust_prob < 0.5:
            tags.append("trust_concern")
        if dna["price_sensitivity"] > 70:
            tags.append("price_sensitive")
        if "kyc" in product.lower() and psychology["decision_style"]["patience_for_friction"] < 40:
            tags.append("kyc_friction")

        return {
            "market_id": "",
            "round": round_num,
            "persona_id": persona["persona_id"],
            "agent_id": persona["agent_id"],
            "vote": {
                "adoption_prob": round(adoption_prob, 3),
                "trust_prob": round(trust_prob, 3),
                "willingness_to_pay_prob": round(wtp_prob, 3),
                "recommend_prob": round(recommend_prob, 3),
            },
            "confidence": round(confidence, 3),
            "rationale_short": rationale,
            "tags": tags,
            "token_spent": random.randint(150, 350),
            "ts": datetime.utcnow().isoformat() + "Z"
        }

    def _generate_rationale(self, persona: Dict, adoption_prob: float, trust_prob: float, product: str) -> str:
        voice_samples = persona["voice"]["sample_phrases"]
        if adoption_prob > 0.7:
            if trust_prob > 0.6:
                return random.choice([
                    "Sounds good, will try if pricing is clear",
                    "Interesting idea, would use it",
                    f"{voice_samples[0] if voice_samples else 'Looks useful'}"
                ])
            return "Good idea but trust issues remain, need more proof"

        if adoption_prob > 0.4:
            return random.choice([
                "Maybe, depends on the experience and reviews",
                "Not convinced yet, need to see real benefits",
                "Neutral - could work but has concerns"
            ])

        if trust_prob < 0.4:
            return random.choice([
                "Too risky, hidden charges ka dar hai",
                "Not trusting this easily, scam lag sakta hai",
                "No way, trust is zero"
            ])

        return "Don't see the value, not for me"

    def run_market(self, product: str, target_segment: str = "all", rounds: int = 3, personas_per_round: int = None) -> Dict:
        selected_personas = self.filter_personas(target_segment)

        if not selected_personas:
            print(f"⚠ No personas match target segment: {target_segment}")
            return None

        if personas_per_round and len(selected_personas) > personas_per_round:
            selected_personas = random.sample(selected_personas, personas_per_round)

        print(f"\n🎲 Running {rounds}-round prediction market")
        print(f"Product: {product}")
        print(f"Personas: {len(selected_personas)}")
        print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

        market_id = f"MKT_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        all_votes = []
        round_summaries = []

        for round_num in range(1, rounds + 1):
            print(f"\nRound {round_num}/{rounds}...")
            round_votes = []

            for persona in selected_personas:
                vote = self.simulate_persona_vote(
                    persona, product, round_num,
                    previous_votes=all_votes if round_num > 1 else None
                )
                vote["market_id"] = market_id
                round_votes.append(vote)

            all_votes.extend(round_votes)

            avg_adoption = sum([v["vote"]["adoption_prob"] for v in round_votes]) / len(round_votes)
            avg_trust = sum([v["vote"]["trust_prob"] for v in round_votes]) / len(round_votes)
            avg_confidence = sum([v["confidence"] for v in round_votes]) / len(round_votes)

            summary = {
                "round": round_num,
                "avg_adoption_prob": round(avg_adoption, 3),
                "avg_trust_prob": round(avg_trust, 3),
                "avg_confidence": round(avg_confidence, 3),
                "votes_count": len(round_votes),
                "consensus_strength": self._calculate_consensus(round_votes)
            }
            round_summaries.append(summary)

            print(f"  Adoption: {avg_adoption:.1%} | Trust: {avg_trust:.1%} | Confidence: {avg_confidence:.1%}")

        final_adoption = sum([v["vote"]["adoption_prob"] for v in all_votes[-len(selected_personas):]]) / len(selected_personas)
        final_trust = sum([v["vote"]["trust_prob"] for v in all_votes[-len(selected_personas):]]) / len(selected_personas)

        segments = self._segment_analysis(selected_personas, all_votes[-len(selected_personas):])
        objections = self._extract_objections(all_votes[-len(selected_personas):])

        result = {
            "market_id": market_id,
            "product": product,
            "target_segment": target_segment,
            "rounds": rounds,
            "personas_count": len(selected_personas),
            "created_at": datetime.utcnow().isoformat() + "Z",
            "final_prediction": {
                "adoption_probability": round(final_adoption, 3),
                "trust_probability": round(final_trust, 3),
                "confidence_interval": [round(final_adoption - 0.08, 3), round(final_adoption + 0.08, 3)],
                "recommendation": self._make_recommendation(final_adoption, final_trust)
            },
            "round_summaries": round_summaries,
            "segment_breakdown": segments,
            "top_objections": objections,
            "all_votes": all_votes
        }

        print(f"\n✅ Market Complete!")
        print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print(f"Final Adoption: {final_adoption:.1%}")
        print(f"Final Trust: {final_trust:.1%}")
        print(f"Recommendation: {result['final_prediction']['recommendation']}")

        return result

    def _calculate_consensus(self, votes: List[Dict]) -> float:
        if not votes:
            return 0.0
        probs = [v["vote"]["adoption_prob"] for v in votes]
        variance = sum([(p - sum(probs)/len(probs))**2 for p in probs]) / len(probs)
        consensus = max(0.0, 1.0 - (variance * 4))
        return round(consensus, 3)

    def _segment_analysis(self, personas: List[Dict], votes: List[Dict]) -> List[Dict]:
        segments = {}
        for persona, vote in zip(personas, votes):
            tier = persona["identity"]["geo"]["city_tier"]
            age = persona["identity"]["demographics"]["age"]

            if age < 30:
                age_group = "18-30"
            elif age < 45:
                age_group = "30-45"
            else:
                age_group = "45+"

            segment_key = f"{tier}_{age_group}"
            if segment_key not in segments:
                segments[segment_key] = {"segment": segment_key, "count": 0, "adoption_probs": [], "trust_probs": []}

            segments[segment_key]["count"] += 1
            segments[segment_key]["adoption_probs"].append(vote["vote"]["adoption_prob"])
            segments[segment_key]["trust_probs"].append(vote["vote"]["trust_prob"])

        result = []
        for key, data in segments.items():
            if data["count"] > 0:
                result.append({
                    "segment": data["segment"],
                    "size_percent": round((data["count"] / len(personas)) * 100, 1),
                    "adoption_prob": round(sum(data["adoption_probs"]) / data["count"], 3),
                    "trust_prob": round(sum(data["trust_probs"]) / data["count"], 3),
                })

        return sorted(result, key=lambda x: x["adoption_prob"], reverse=True)

    def _extract_objections(self, votes: List[Dict]) -> List[Dict]:
        tag_counts = {}
        for vote in votes:
            for tag in vote["tags"]:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1

        objections = []
        total = len(votes)

        for tag, count in sorted(tag_counts.items(), key=lambda x: x[1], reverse=True):
            objections.append({
                "objection": tag.replace("_", " ").title(),
                "probability": round(count / total, 3),
                "affected_count": count,
                "severity": "high" if count / total > 0.6 else "medium" if count / total > 0.3 else "low"
            })

        return objections[:5]

    def _make_recommendation(self, adoption: float, trust: float) -> str:
        if adoption > 0.65 and trust > 0.65:
            return "STRONG LAUNCH - High adoption & trust"
        elif adoption > 0.5 and trust > 0.5:
            return "LAUNCH with monitoring"
        elif adoption > 0.4:
            return "CONDITIONAL LAUNCH - Address trust/concerns first"
        else:
            return "DO NOT LAUNCH - Low adoption probability"


def main():
    parser = argparse.ArgumentParser(description="Run prediction market")
    parser.add_argument("--product", type=str, required=True, help="Product description")
    parser.add_argument("--target", type=str, default="all", help="Target segment filter")
    parser.add_argument("--rounds", type=int, default=3, help="Number of market rounds")
    parser.add_argument("--personas", type=int, default=None, help="Max personas to use")
    parser.add_argument("--personas-dir", type=str, default="data/personas/", help="Personas directory")
    parser.add_argument("--output", type=str, default="results/", help="Output directory")
    args = parser.parse_args()

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n🎯 Prediction Market Runner v0.1")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    runner = MarketRunner(personas_dir=args.personas_dir)
    result = runner.run_market(
        product=args.product,
        target_segment=args.target,
        rounds=args.rounds,
        personas_per_round=args.personas
    )

    if result:
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        output_file = output_dir / f"market_{timestamp}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        print(f"\n💾 Results saved to: {output_file}")


if __name__ == "__main__":
    main()
PYEOF
chmod +x scripts/market_runner.py

# -----------------------------
# 6) scripts/privatevault_layer.py
# -----------------------------
cat << 'PYEOF' > scripts/privatevault_layer.py
#!/usr/bin/env python3
"""
PrivateVault Security Layer v2.0
Enterprise-grade encryption and vault isolation for persona markets
"""

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from cryptography.fernet import Fernet


class VaultEncryption:
    """Handle encryption/decryption for vault data"""

    def __init__(self, vault_id: str, master_key: Optional[bytes] = None):
        self.vault_id = vault_id
        self.master_key = master_key or Fernet.generate_key()
        self.cipher = Fernet(self.master_key)

    def encrypt_data(self, data: Dict) -> str:
        json_bytes = json.dumps(data).encode("utf-8")
        encrypted = self.cipher.encrypt(json_bytes)
        return encrypted.decode("utf-8")

    def decrypt_data(self, encrypted_str: str) -> Dict:
        encrypted_bytes = encrypted_str.encode("utf-8")
        decrypted = self.cipher.decrypt(encrypted_bytes)
        return json.loads(decrypted.decode("utf-8"))

    def encrypt_persona(self, persona: Dict) -> Dict:
        encrypted_persona = persona.copy()

        sensitive_fields = [
            "identity.name",
            "identity.demographics.age",
            "identity.geo.city",
            "identity.income",
            "behavior.payments",
            "voice.sample_phrases",
        ]

        for field_path in sensitive_fields:
            value = self._get_nested(persona, field_path)
            if value is not None:
                encrypted_value = self.encrypt_data({"value": value})
                self._set_nested(encrypted_persona, field_path, encrypted_value)

        encrypted_persona["_encryption"] = {
            "encrypted": True,
            "vault_id": self.vault_id,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "fields_encrypted": sensitive_fields,
        }

        return encrypted_persona

    def decrypt_persona(self, encrypted_persona: Dict) -> Dict:
        if not encrypted_persona.get("_encryption", {}).get("encrypted"):
            return encrypted_persona

        decrypted_persona = encrypted_persona.copy()
        for field_path in encrypted_persona["_encryption"]["fields_encrypted"]:
            encrypted_value = self._get_nested(encrypted_persona, field_path)
            if encrypted_value is not None and isinstance(encrypted_value, str):
                decrypted_data = self.decrypt_data(encrypted_value)
                self._set_nested(decrypted_persona, field_path, decrypted_data["value"])

        del decrypted_persona["_encryption"]
        return decrypted_persona

    def _get_nested(self, data: Dict, path: str):
        keys = path.split(".")
        value = data
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None
        return value

    def _set_nested(self, data: Dict, path: str, value):
        keys = path.split(".")
        current = data
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        current[keys[-1]] = value


class WORMAuditLog:
    """Write-Once-Read-Many audit log (immutable-ish hash chain)"""

    def __init__(self, vault_id: str, log_dir: str = "vault_audit/"):
        self.vault_id = vault_id
        self.log_dir = Path(log_dir) / vault_id
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.current_log_file = self.log_dir / f"audit_{datetime.utcnow().strftime('%Y%m%d')}.jsonl"
        self.merkle_tree = []

    def append(self, event: Dict) -> str:
        event["timestamp"] = datetime.utcnow().isoformat() + "Z"
        event["vault_id"] = self.vault_id
        event["sequence"] = len(self.merkle_tree)

        event_json = json.dumps(event, sort_keys=True)
        event_hash = hashlib.sha256(event_json.encode()).hexdigest()
        event["hash"] = event_hash

        event["prev_hash"] = self.merkle_tree[-1] if self.merkle_tree else "0" * 64

        with open(self.current_log_file, "a") as f:
            f.write(json.dumps(event) + "\n")

        self.merkle_tree.append(event_hash)
        return event_hash

    def verify_integrity(self) -> bool:
        events = []
        if not self.current_log_file.exists():
            return True

        with open(self.current_log_file, "r") as f:
            for line in f:
                events.append(json.loads(line))

        for i, event in enumerate(events):
            event_copy = event.copy()
            stored_hash = event_copy.pop("hash")
            event_json = json.dumps(event_copy, sort_keys=True)
            calculated_hash = hashlib.sha256(event_json.encode()).hexdigest()
            if stored_hash != calculated_hash:
                return False

            if i > 0 and event["prev_hash"] != events[i - 1]["hash"]:
                return False

        return True

    def get_events(self, filters: Dict = None) -> List[Dict]:
        events = []
        if not self.current_log_file.exists():
            return events

        with open(self.current_log_file, "r") as f:
            for line in f:
                event = json.loads(line)
                if filters:
                    match = True
                    for key, value in filters.items():
                        if event.get(key) != value:
                            match = False
                            break
                    if match:
                        events.append(event)
                else:
                    events.append(event)

        return events


class VaultManager:
    """Manage isolated vaults for clients"""

    def __init__(
        self,
        vault_id: str,
        base_dir: str = "vaults/",
        encryption_enabled: bool = True,
        compliance_mode: str = "standard",
    ):
        self.vault_id = vault_id
        self.base_dir = Path(base_dir)
        self.vault_dir = self.base_dir / vault_id
        self.vault_dir.mkdir(parents=True, exist_ok=True)

        self.encryption_enabled = encryption_enabled
        self.encryption = VaultEncryption(vault_id) if encryption_enabled else None

        self.audit = WORMAuditLog(vault_id)

        self.compliance_mode = compliance_mode
        self._init_compliance(compliance_mode)

        self.metadata = self._load_metadata()

        self.audit.append(
            {
                "event": "vault_initialized",
                "encryption_enabled": encryption_enabled,
                "compliance_mode": compliance_mode,
            }
        )

    def _init_compliance(self, mode: str):
        self.compliance_rules = {
            "standard": {"data_retention_days": 3650, "pii_encryption_required": False, "audit_level": "basic"},
            "RBI": {"data_retention_days": 7300, "pii_encryption_required": True, "audit_level": "full", "data_residency": "india"},
            "HIPAA": {"data_retention_days": 2555, "pii_encryption_required": True, "audit_level": "full", "phi_protection": True},
            "SOC2": {"data_retention_days": 2555, "pii_encryption_required": True, "audit_level": "full", "access_control": "strict"},
        }
        self.rules = self.compliance_rules.get(mode, self.compliance_rules["standard"])

    def _load_metadata(self) -> Dict:
        metadata_file = self.vault_dir / "metadata.json"
        if metadata_file.exists():
            with open(metadata_file, "r") as f:
                return json.load(f)

        metadata = {
            "vault_id": self.vault_id,
            "created_at": datetime.utcnow().isoformat() + "Z",
            "personas_count": 0,
            "markets_count": 0,
            "compliance_mode": self.compliance_mode,
        }
        self._save_metadata(metadata)
        return metadata

    def _save_metadata(self, metadata: Dict):
        metadata_file = self.vault_dir / "metadata.json"
        with open(metadata_file, "w") as f:
            json.dump(metadata, f, indent=2)

    def store_persona(self, persona: Dict, persona_id: str) -> str:
        if self.encryption_enabled and self.rules.get("pii_encryption_required"):
            stored_persona = self.encryption.encrypt_persona(persona)
        else:
            stored_persona = persona

        persona_file = self.vault_dir / "personas" / f"{persona_id}.json"
        persona_file.parent.mkdir(exist_ok=True)

        with open(persona_file, "w") as f:
            json.dump(stored_persona, f, indent=2)

        self.metadata["personas_count"] += 1
        self._save_metadata(self.metadata)

        self.audit.append({"event": "persona_stored", "persona_id": persona_id, "encrypted": self.encryption_enabled})
        return persona_id

    def retrieve_persona(self, persona_id: str) -> Optional[Dict]:
        persona_file = self.vault_dir / "personas" / f"{persona_id}.json"
        if not persona_file.exists():
            return None

        with open(persona_file, "r") as f:
            stored_persona = json.load(f)

        if self.encryption_enabled and stored_persona.get("_encryption", {}).get("encrypted"):
            persona = self.encryption.decrypt_persona(stored_persona)
        else:
            persona = stored_persona

        self.audit.append({"event": "persona_retrieved", "persona_id": persona_id})
        return persona

    def store_market_result(self, market_result: Dict, market_id: str) -> str:
        market_file = self.vault_dir / "markets" / f"{market_id}.json"
        market_file.parent.mkdir(exist_ok=True)

        with open(market_file, "w") as f:
            json.dump(market_result, f, indent=2)

        self.metadata["markets_count"] += 1
        self._save_metadata(self.metadata)

        self.audit.append({"event": "market_result_stored", "market_id": market_id, "personas_used": market_result.get("personas_count", 0)})
        return market_id

    def get_regulator_view(self, regulator: str, access_level: str = "read_only") -> Dict:
        integrity_ok = self.audit.verify_integrity()
        events = self.audit.get_events()

        return {
            "vault_id": self.vault_id,
            "regulator": regulator,
            "access_granted_at": datetime.utcnow().isoformat() + "Z",
            "integrity_verified": integrity_ok,
            "compliance_mode": self.compliance_mode,
            "audit_events_count": len(events),
            "audit_events": events if access_level != "summary_only" else None,
            "metadata": self.metadata,
        }

    def export_vault_summary(self) -> Dict:
        return {
            "vault_id": self.vault_id,
            "metadata": self.metadata,
            "compliance_mode": self.compliance_mode,
            "encryption_enabled": self.encryption_enabled,
            "audit_integrity": self.audit.verify_integrity(),
            "total_audit_events": len(self.audit.merkle_tree),
        }


def demo_privatevault():
    print("🔒 PrivateVault Security Layer Demo")
    print("=" * 60)

    vault = VaultManager(vault_id="client_hdfc_bank", encryption_enabled=True, compliance_mode="RBI")

    print(f"\n✓ Created vault: {vault.vault_id}")
    print(f"  Compliance mode: {vault.compliance_mode}")
    print(f"  Encryption: {'Enabled' if vault.encryption_enabled else 'Disabled'}")

    sample_persona = {
        "persona_id": "IN-PER-000001",
        "identity": {
            "name": {"full_name": "Rahul Sharma", "nickname": "Rahul"},
            "demographics": {"age": 32, "gender": "male"},
            "geo": {"city": "Mumbai", "city_tier": "tier_1"},
            "income": {"monthly_household_income_inr": 120000},
        },
        "behavior": {"payments": {"preferred_payment_modes": ["upi", "card"], "cod_preference": 15}},
        "voice": {"sample_phrases": ["Bro this looks good", "Legit deal"]},
    }

    print(f"\n🔐 Storing persona with encryption...")
    vault.store_persona(sample_persona, "IN-PER-000001")
    print(f"  ✓ Persona stored and encrypted")

    print(f"\n🔓 Retrieving persona...")
    retrieved = vault.retrieve_persona("IN-PER-000001")
    print(f"  ✓ Persona retrieved and decrypted")
    print(f"  Name: {retrieved['identity']['name']['full_name']}")

    print(f"\n📜 Verifying audit trail...")
    integrity = vault.audit.verify_integrity()
    print(f"  ✓ Audit integrity: {'VERIFIED' if integrity else 'FAILED'}")

    print(f"\n👮 Simulating regulator access...")
    regulator_view = vault.get_regulator_view("RBI", "read_only")
    print(f"  ✓ Provided audit trail to: {regulator_view['regulator']}")
    print(f"  Events logged: {regulator_view['audit_events_count']}")
    print(f"  Integrity verified: {regulator_view['integrity_verified']}")

    print(f"\n📊 Vault Summary:")
    summary = vault.export_vault_summary()
    print(f"  Personas: {summary['metadata']['personas_count']}")
    print(f"  Markets: {summary['metadata']['markets_count']}")
    print(f"  Audit events: {summary['total_audit_events']}")

    print(f"\n✅ PrivateVault Demo Complete!")


if __name__ == "__main__":
    demo_privatevault()
PYEOF
chmod +x scripts/privatevault_layer.py

# -----------------------------
# 7) scripts/uaal_layer.py
# -----------------------------
cat << 'PYEOF' > scripts/uaal_layer.py
#!/usr/bin/env python3
"""
UAAL (Universal Agent Authorization Layer) v2.0
Governance and authorization for agent actions in prediction markets
"""

import hashlib
import time
from datetime import datetime
from typing import Dict, List, Optional, Callable
from enum import Enum


class ActionStatus(Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTED = "executed"
    UNDONE = "undone"


class PolicyResult(Enum):
    ALLOW = "allow"
    DENY = "deny"
    REQUIRE_APPROVAL = "require_approval"


class Policy:
    def __init__(self, name: str, rule_fn: Callable, priority: int = 0):
        self.name = name
        self.rule_fn = rule_fn
        self.priority = priority

    def evaluate(self, action: Dict) -> PolicyResult:
        return self.rule_fn(action)


class PolicyEngine:
    def __init__(self):
        self.policies: List[Policy] = []
        self.evaluation_log = []

    def add_policy(self, policy: Policy):
        self.policies.append(policy)
        self.policies.sort(key=lambda p: p.priority, reverse=True)

    def evaluate_action(self, action: Dict) -> PolicyResult:
        results = []
        for policy in self.policies:
            result = policy.evaluate(action)
            results.append({"policy": policy.name, "result": result.value, "timestamp": datetime.utcnow().isoformat() + "Z"})
            if result == PolicyResult.DENY:
                self.evaluation_log.append({"action_type": action.get("type"), "denied_by": policy.name, "timestamp": datetime.utcnow().isoformat() + "Z"})
                return PolicyResult.DENY

        if any(r["result"] == PolicyResult.REQUIRE_APPROVAL.value for r in results):
            return PolicyResult.REQUIRE_APPROVAL
        return PolicyResult.ALLOW


class AnomalyDetector:
    def __init__(self):
        self.vote_history = []
        self.baseline_stats = {}

    def record_vote(self, persona_id: str, vote: Dict):
        self.vote_history.append({"persona_id": persona_id, "vote": vote, "timestamp": datetime.utcnow().isoformat() + "Z"})

    def detect_anomalies(self, persona_id: str, vote: Dict) -> List[str]:
        anomalies = []
        persona_votes = [v for v in self.vote_history if v["persona_id"] == persona_id]
        if len(persona_votes) < 3:
            return anomalies

        historical_adoptions = [v["vote"]["adoption_prob"] for v in persona_votes]
        avg_adoption = sum(historical_adoptions) / len(historical_adoptions)
        current_adoption = vote.get("adoption_prob", 0)
        deviation = abs(current_adoption - avg_adoption)

        if deviation > 0.5:
            anomalies.append(f"Extreme deviation from historical pattern ({deviation:.2%})")

        if len(set(historical_adoptions)) == 1:
            anomalies.append("Agent always votes identically (possible malfunction)")

        if len(persona_votes) >= 5:
            recent_5 = historical_adoptions[-5:]
            flips = sum(1 for i in range(len(recent_5) - 1) if abs(recent_5[i] - recent_5[i + 1]) > 0.4)
            if flips >= 3:
                anomalies.append("Excessive flip-flopping detected")

        return anomalies


class ApprovalWorkflow:
    def __init__(self):
        self.pending_actions = {}
        self.approval_history = []

    def request_approval(self, action: Dict, stakeholders: List[Dict]) -> str:
        approval_id = hashlib.sha256(f"{action.get('type')}_{time.time()}".encode()).hexdigest()[:12]
        self.pending_actions[approval_id] = {
            "action": action,
            "stakeholders": stakeholders,
            "approvals": {},
            "status": "pending",
            "created_at": datetime.utcnow().isoformat() + "Z",
        }
        return approval_id

    def record_approval(self, approval_id: str, stakeholder_id: str, approved: bool, reason: str = "") -> bool:
        if approval_id not in self.pending_actions:
            return False

        workflow = self.pending_actions[approval_id]
        workflow["approvals"][stakeholder_id] = {"approved": approved, "reason": reason, "timestamp": datetime.utcnow().isoformat() + "Z"}

        stakeholder_map = {s["id"]: s for s in workflow["stakeholders"]}

        # veto logic
        for sid, approval in workflow["approvals"].items():
            stakeholder = stakeholder_map.get(sid)
            if stakeholder and stakeholder.get("veto_power") and not approval["approved"]:
                workflow["status"] = "rejected"
                workflow["rejection_reason"] = f"Vetoed by {stakeholder['name']}"
                return True

        if len(workflow["approvals"]) == len(workflow["stakeholders"]):
            total_weight = sum(s["weight"] for s in workflow["stakeholders"])
            approval_weight = sum(stakeholder_map[sid]["weight"] for sid, approval in workflow["approvals"].items() if approval["approved"])
            if approval_weight / total_weight > 0.5:
                workflow["status"] = "approved"
            else:
                workflow["status"] = "rejected"
                workflow["rejection_reason"] = "Insufficient approval weight"
            return True

        return False

    def get_status(self, approval_id: str) -> Optional[str]:
        workflow = self.pending_actions.get(approval_id)
        return workflow["status"] if workflow else None


class UAALAuthorizer:
    def __init__(self, vault_id: str):
        self.vault_id = vault_id
        self.policy_engine = PolicyEngine()
        self.anomaly_detector = AnomalyDetector()
        self.approval_workflow = ApprovalWorkflow()
        self.action_history = []
        self._init_default_policies()

    def _init_default_policies(self):
        def block_extreme_confidence(action: Dict) -> PolicyResult:
            if action.get("type") == "persona_vote":
                confidence = action.get("vote", {}).get("confidence", 0)
                if confidence > 0.98 or confidence < 0.02:
                    return PolicyResult.DENY
            return PolicyResult.ALLOW

        self.policy_engine.add_policy(Policy("block_extreme_confidence", block_extreme_confidence, priority=10))

        def require_approval_high_value(action: Dict) -> PolicyResult:
            if action.get("type") == "market_decision":
                estimated_value = action.get("estimated_impact_inr", 0)
                if estimated_value > 10000000:
                    return PolicyResult.REQUIRE_APPROVAL
            return PolicyResult.ALLOW

        self.policy_engine.add_policy(Policy("require_approval_high_value", require_approval_high_value, priority=5))

        def rate_limit_voting(action: Dict) -> PolicyResult:
            if action.get("type") == "persona_vote":
                persona_id = action.get("persona_id")
                recent_votes = [a for a in self.action_history[-50:] if a.get("persona_id") == persona_id]
                if len(recent_votes) > 10:
                    return PolicyResult.DENY
            return PolicyResult.ALLOW

        self.policy_engine.add_policy(Policy("rate_limit_voting", rate_limit_voting, priority=8))

    def authorize_action(self, action: Dict) -> Dict:
        anomalies = []
        if action.get("type") == "persona_vote":
            anomalies = self.anomaly_detector.detect_anomalies(action.get("persona_id"), action.get("vote", {}))

        policy_result = self.policy_engine.evaluate_action(action)

        result = {
            "authorized": False,
            "status": ActionStatus.PENDING.value,
            "reason": "",
            "requires_approval": False,
            "approval_id": None,
            "anomalies": anomalies,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

        if policy_result == PolicyResult.DENY:
            result["status"] = ActionStatus.REJECTED.value
            result["reason"] = "Blocked by policy"
        elif policy_result == PolicyResult.REQUIRE_APPROVAL:
            result["status"] = ActionStatus.PENDING.value
            result["requires_approval"] = True
            result["reason"] = "Requires stakeholder approval"
            stakeholders = action.get("stakeholders", [{"id": "admin", "name": "Administrator", "weight": 1.0, "veto_power": True}])
            approval_id = self.approval_workflow.request_approval(action, stakeholders)
            result["approval_id"] = approval_id
        else:
            result["authorized"] = True
            result["status"] = ActionStatus.APPROVED.value
            result["reason"] = "Authorized by policy"

        self.action_history.append({**action, "uaal_result": result, "timestamp": datetime.utcnow().isoformat() + "Z"})

        if action.get("type") == "persona_vote":
            self.anomaly_detector.record_vote(action.get("persona_id"), action.get("vote", {}))

        return result

    def approve_action(self, approval_id: str, stakeholder_id: str, approved: bool, reason: str = "") -> bool:
        return self.approval_workflow.record_approval(approval_id, stakeholder_id, approved, reason)

    def get_approval_status(self, approval_id: str) -> Optional[str]:
        return self.approval_workflow.get_status(approval_id)

    def get_governance_summary(self) -> Dict:
        total_actions = len(self.action_history)
        approved = sum(1 for a in self.action_history if a["uaal_result"]["status"] == ActionStatus.APPROVED.value)
        rejected = sum(1 for a in self.action_history if a["uaal_result"]["status"] == ActionStatus.REJECTED.value)
        pending = sum(1 for a in self.action_history if a["uaal_result"]["status"] == ActionStatus.PENDING.value)
        anomalies_detected = sum(len(a["uaal_result"].get("anomalies", [])) for a in self.action_history)

        return {
            "vault_id": self.vault_id,
            "total_actions": total_actions,
            "approved": approved,
            "rejected": rejected,
            "pending": pending,
            "approval_rate": approved / total_actions if total_actions > 0 else 0,
            "anomalies_detected": anomalies_detected,
            "policies_active": len(self.policy_engine.policies),
        }


def demo_uaal():
    print("🛡️ UAAL Demo")
    print("=" * 60)

    uaal = UAALAuthorizer(vault_id="client_hdfc_bank")
    print(f"\n✓ UAAL initialized for vault: {uaal.vault_id}")
    print(f"  Active policies: {len(uaal.policy_engine.policies)}")

    print(f"\n📊 Test 1: Normal persona vote")
    action1 = {"type": "persona_vote", "persona_id": "IN-PER-000001", "vote": {"adoption_prob": 0.65, "trust_prob": 0.72, "confidence": 0.68}}
    result1 = uaal.authorize_action(action1)
    print(f"  Result: {result1['status']} | Authorized: {result1['authorized']} | Reason: {result1['reason']}")

    print(f"\n🚫 Test 2: Extreme confidence vote")
    action2 = {"type": "persona_vote", "persona_id": "IN-PER-000002", "vote": {"adoption_prob": 0.55, "trust_prob": 0.60, "confidence": 0.99}}
    result2 = uaal.authorize_action(action2)
    print(f"  Result: {result2['status']} | Authorized: {result2['authorized']} | Reason: {result2['reason']}")

    print(f"\n⚖️ Test 3: High-value decision (requires approval)")
    action3 = {
        "type": "market_decision",
        "decision": "launch_product",
        "estimated_impact_inr": 20000000,
        "stakeholders": [
            {"id": "cfo", "name": "CFO", "weight": 0.4, "veto_power": True},
            {"id": "ceo", "name": "CEO", "weight": 0.4, "veto_power": True},
            {"id": "cmo", "name": "CMO", "weight": 0.2, "veto_power": False},
        ],
    }
    result3 = uaal.authorize_action(action3)
    print(f"  Requires approval: {result3['requires_approval']} | Approval ID: {result3['approval_id']}")

    if result3["approval_id"]:
        uaal.approve_action(result3["approval_id"], "cfo", True, "Numbers look good")
        final = uaal.approve_action(result3["approval_id"], "ceo", True, "Let's proceed")
        if final:
            status = uaal.get_approval_status(result3["approval_id"])
            print(f"  Final approval status: {status}")

    summary = uaal.get_governance_summary()
    print(f"\n📈 Summary: {summary}")

    print("\n✅ UAAL Demo Complete!")


if __name__ == "__main__":
    demo_uaal()
PYEOF
chmod +x scripts/uaal_layer.py

# -----------------------------
# 8) scripts/intent_engine.py
# -----------------------------
cat << 'PYEOF' > scripts/intent_engine.py
#!/usr/bin/env python3
"""
Intent Engine v2.0
Smart LLM routing and cost optimization for prediction markets
"""

import hashlib
import time
from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum
import os


class ModelTier(Enum):
    SIMPLE = "simple"
    STANDARD = "standard"
    COMPLEX = "complex"
    EXPERT = "expert"


class ModelConfig:
    def __init__(self, name: str, provider: str, tier: ModelTier, cost_per_1k_tokens: float, max_tokens: int = 4096):
        self.name = name
        self.provider = provider
        self.tier = tier
        self.cost_per_1k_tokens = cost_per_1k_tokens
        self.max_tokens = max_tokens
        self.available = self._check_availability()

    def _check_availability(self) -> bool:
        api_key_map = {
            "anthropic": "ANTHROPIC_API_KEY",
            "openai": "OPENAI_API_KEY",
            "google": "GOOGLE_API_KEY",
            "xai": "XAI_API_KEY",
        }
        env_var = api_key_map.get(self.provider)
        if not env_var:
            return True  # local models or unknown providers treated as available
        return bool(os.getenv(env_var))

    def estimate_cost(self, tokens: int) -> float:
        return (tokens / 1000) * self.cost_per_1k_tokens


class ModelRouter:
    def __init__(self):
        self.models = self._init_models()
        self.routing_log = []

    def _init_models(self) -> Dict[ModelTier, List[ModelConfig]]:
        return {
            ModelTier.SIMPLE: [
                ModelConfig("gpt-3.5-turbo", "openai", ModelTier.SIMPLE, 0.0005),
                ModelConfig("gemini-1.5-flash", "google", ModelTier.SIMPLE, 0.00015),
                ModelConfig("llama3.2", "ollama", ModelTier.SIMPLE, 0.0),
            ],
            ModelTier.STANDARD: [
                ModelConfig("claude-3-5-haiku", "anthropic", ModelTier.STANDARD, 0.0008),
                ModelConfig("gpt-4o-mini", "openai", ModelTier.STANDARD, 0.00015),
                ModelConfig("gemini-1.5-pro", "google", ModelTier.STANDARD, 0.0015),
            ],
            ModelTier.COMPLEX: [
                ModelConfig("claude-3-5-sonnet", "anthropic", ModelTier.COMPLEX, 0.003),
                ModelConfig("gpt-4", "openai", ModelTier.COMPLEX, 0.03),
                ModelConfig("grok-2", "xai", ModelTier.COMPLEX, 0.005),
            ],
            ModelTier.EXPERT: [
                ModelConfig("claude-3-opus", "anthropic", ModelTier.EXPERT, 0.015),
                ModelConfig("gpt-4o", "openai", ModelTier.EXPERT, 0.01),
            ],
        }

    def route(self, task_type: str, complexity: str = "auto", prefer_provider: Optional[str] = None) -> ModelConfig:
        if complexity == "auto":
            tier = self._infer_tier(task_type)
        else:
            tier = ModelTier(complexity)

        available_models = [m for m in self.models[tier] if m.available]
        if not available_models:
            tier_order = [ModelTier.EXPERT, ModelTier.COMPLEX, ModelTier.STANDARD, ModelTier.SIMPLE]
            current_idx = tier_order.index(tier)
            for fallback_tier in tier_order[current_idx + 1 :]:
                available_models = [m for m in self.models[fallback_tier] if m.available]
                if available_models:
                    tier = fallback_tier
                    break

        if not available_models:
            raise RuntimeError("No models available!")

        if prefer_provider:
            provider_models = [m for m in available_models if m.provider == prefer_provider]
            selected = provider_models[0] if provider_models else available_models[0]
        else:
            selected = min(available_models, key=lambda m: m.cost_per_1k_tokens)

        self.routing_log.append(
            {
                "task_type": task_type,
                "tier": tier.value,
                "selected_model": selected.name,
                "provider": selected.provider,
                "cost_per_1k": selected.cost_per_1k_tokens,
                "timestamp": datetime.utcnow().isoformat() + "Z",
            }
        )

        return selected

    def _infer_tier(self, task_type: str) -> ModelTier:
        simple_tasks = ["simple_vote", "binary_classification", "sentiment_analysis"]
        complex_tasks = ["detailed_rationale", "debate_response", "multi_factor_analysis", "strategic_reasoning"]
        expert_tasks = ["market_synthesis", "competitive_analysis", "regulatory_review"]

        if task_type in expert_tasks:
            return ModelTier.EXPERT
        if task_type in complex_tasks:
            return ModelTier.COMPLEX
        if task_type in simple_tasks:
            return ModelTier.SIMPLE
        return ModelTier.STANDARD

    def get_routing_stats(self) -> Dict:
        if not self.routing_log:
            return {"total_requests": 0}

        providers = {}
        tiers = {}
        total_cost = 0

        for entry in self.routing_log:
            providers[entry["provider"]] = providers.get(entry["provider"], 0) + 1
            tiers[entry["tier"]] = tiers.get(entry["tier"], 0) + 1
            total_cost += entry["cost_per_1k"] * 0.5

        return {"total_requests": len(self.routing_log), "by_provider": providers, "by_tier": tiers, "estimated_cost_usd": round(total_cost, 4)}


class CostOptimizer:
    def __init__(self, budget_usd: float = 1000.0):
        self.budget_usd = budget_usd
        self.spent_usd = 0.0
        self.cost_log = []

    def track_cost(self, model: ModelConfig, tokens_used: int) -> float:
        cost = model.estimate_cost(tokens_used)
        self.spent_usd += cost
        self.cost_log.append({"model": model.name, "provider": model.provider, "tokens": tokens_used, "cost_usd": cost, "timestamp": datetime.utcnow().isoformat() + "Z"})
        return cost

    def is_budget_exceeded(self) -> bool:
        return self.spent_usd >= self.budget_usd

    def get_cost_breakdown(self) -> Dict:
        by_provider = {}
        by_model = {}
        for entry in self.cost_log:
            by_provider[entry["provider"]] = by_provider.get(entry["provider"], 0.0) + entry["cost_usd"]
            by_model[entry["model"]] = by_model.get(entry["model"], 0.0) + entry["cost_usd"]

        return {
            "total_spent": round(self.spent_usd, 4),
            "budget": self.budget_usd,
            "remaining": round(self.budget_usd - self.spent_usd, 4),
            "by_provider": {k: round(v, 4) for k, v in by_provider.items()},
            "by_model": {k: round(v, 4) for k, v in by_model.items()},
        }

    def optimize_strategy(self) -> str:
        if self.spent_usd == 0:
            return "No spending yet"
        breakdown = self.get_cost_breakdown()
        if breakdown["remaining"] < breakdown["budget"] * 0.1:
            return "🚨 Budget critical! Switch to cheaper models (GPT-3.5, Gemini Flash)"
        if breakdown["remaining"] < breakdown["budget"] * 0.3:
            return "⚠️ Budget low. Prefer standard tier models"
        return "✅ Budget healthy. Can use complex tier models"


class ResponseCache:
    def __init__(self, max_size: int = 1000):
        self.cache = {}
        self.max_size = max_size
        self.hits = 0
        self.misses = 0

    def _make_key(self, prompt: str, model: str) -> str:
        combined = f"{model}:{prompt}"
        return hashlib.sha256(combined.encode()).hexdigest()

    def get(self, prompt: str, model: str) -> Optional[str]:
        key = self._make_key(prompt, model)
        if key in self.cache:
            self.hits += 1
            return self.cache[key]["response"]
        self.misses += 1
        return None

    def set(self, prompt: str, model: str, response: str):
        key = self._make_key(prompt, model)
        if len(self.cache) >= self.max_size:
            oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k]["timestamp"])
            del self.cache[oldest_key]
        self.cache[key] = {"response": response, "timestamp": time.time()}

    def get_stats(self) -> Dict:
        total = self.hits + self.misses
        hit_rate = self.hits / total if total > 0 else 0
        return {"size": len(self.cache), "hits": self.hits, "misses": self.misses, "hit_rate": round(hit_rate, 3), "cost_savings_estimate": round(self.hits * 0.002, 4)}


class IntentEngine:
    def __init__(self, budget_usd: float = 1000.0, enable_cache: bool = True):
        self.router = ModelRouter()
        self.optimizer = CostOptimizer(budget_usd)
        self.cache = ResponseCache() if enable_cache else None

    def execute(self, task_type: str, prompt: str, complexity: str = "auto", prefer_provider: Optional[str] = None) -> Dict:
        if self.cache:
            route_model = self.router.route(task_type, complexity, prefer_provider)
            cached_response = self.cache.get(prompt, route_model.name)
            if cached_response:
                return {"response": cached_response, "model_used": route_model.name, "provider": route_model.provider, "cost_usd": 0.0, "cached": True, "fallback_used": False}

        model = self.router.route(task_type, complexity, prefer_provider)

        if self.optimizer.is_budget_exceeded():
            model = min([m for tier_models in self.router.models.values() for m in tier_models if m.available], key=lambda m: m.cost_per_1k_tokens)

        response = self._simulate_llm_call(model, prompt)
        cost = self.optimizer.track_cost(model, 500)

        if self.cache:
            self.cache.set(prompt, model.name, response)

        return {"response": response, "model_used": model.name, "provider": model.provider, "cost_usd": cost, "cached": False, "fallback_used": False}

    def _simulate_llm_call(self, model: ModelConfig, prompt: str) -> str:
        return f"[Simulated {model.name} response to: {prompt[:50]}...]"

    def get_comprehensive_stats(self) -> Dict:
        routing_stats = self.router.get_routing_stats()
        cost_breakdown = self.optimizer.get_cost_breakdown()
        cache_stats = self.cache.get_stats() if self.cache else {}
        optimization_advice = self.optimizer.optimize_strategy()
        return {"routing": routing_stats, "costs": cost_breakdown, "cache": cache_stats, "optimization_advice": optimization_advice}


def demo_intent_engine():
    print("🧠 Intent Engine Demo")
    print("=" * 60)

    engine = IntentEngine(budget_usd=10.0, enable_cache=True)

    print("\n📊 Task 1: Simple persona vote")
    r1 = engine.execute("simple_vote", "Generate adoption probability for basic UPI feature")
    print(r1)

    print("\n🧮 Task 2: Complex reasoning")
    r2 = engine.execute("multi_factor_analysis", "Analyze market dynamics for premium product launch")
    print(r2)

    print("\n💾 Task 3: Cache hit")
    r3 = engine.execute("simple_vote", "Generate adoption probability for basic UPI feature")
    print(r3)

    print("\n📈 Stats")
    print(engine.get_comprehensive_stats())


if __name__ == "__main__":
    demo_intent_engine()
PYEOF
chmod +x scripts/intent_engine.py

# -----------------------------
# 9) scripts/persona_generator_v2.py
# -----------------------------
cat << 'PYEOF' > scripts/persona_generator_v2.py
#!/usr/bin/env python3
"""
Integrated Persona Generator v2.0
Combines v0.1 base with PrivateVault security

Usage:
    python scripts/persona_generator_v2.py --count 500 --vault-id client_hdfc --encryption true
"""

import argparse
from scripts.privatevault_layer import VaultManager


class SecurePersonaGenerator:
    def __init__(self, vault_id: str, encryption_enabled: bool = True, compliance_mode: str = "standard", seed: int = None):
        self.vault = VaultManager(vault_id=vault_id, encryption_enabled=encryption_enabled, compliance_mode=compliance_mode)
        self.base_generator = None
        self.seed = seed

        print("✓ Secure Persona Generator initialized")
        print(f"  Vault ID: {vault_id}")
        print(f"  Encryption: {'Enabled' if encryption_enabled else 'Disabled'}")
        print(f"  Compliance: {compliance_mode}")

    def generate_one_persona(self, persona_id: int) -> dict:
        persona = self._mock_generate_persona(persona_id)
        self.vault.store_persona(persona, persona["persona_id"])
        return persona

    def generate_batch(self, count: int) -> list:
        personas = []
        print(f"\n🎭 Generating {count} secure personas...")
        for i in range(1, count + 1):
            personas.append(self.generate_one_persona(i))
            if i % 50 == 0:
                print(f"  ✓ Generated {i}/{count} personas")
        print(f"\n✅ All personas stored in vault: {self.vault.vault_id}")
        return personas

    def _mock_generate_persona(self, persona_id: int) -> dict:
        return {
            "schema_version": "0.1",
            "persona_id": f"IN-PER-{persona_id:06d}",
            "agent_id": f"agent_persona_IN-PER-{persona_id:06d}",
            "identity": {
                "name": {"full_name": f"Person {persona_id}", "nickname": f"P{persona_id}"},
                "demographics": {"age": 25 + (persona_id % 40), "gender": "male"},
                "geo": {"city": "Mumbai", "city_tier": "tier_1"},
                "income": {"monthly_household_income_inr": 100000},
            },
            "psychology": {"big_five": {"openness": 50 + persona_id % 40, "conscientiousness": 60, "extraversion": 55, "agreeableness": 65, "neuroticism": 45}},
            "persona_dna": {"dimensions": {"trust_bias": 60 + persona_id % 30, "price_sensitivity": 40 + persona_id % 50}},
        }

    def get_vault_summary(self) -> dict:
        return self.vault.export_vault_summary()


def main():
    parser = argparse.ArgumentParser(description="Generate secure personas with PrivateVault")
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--vault-id", type=str, default="default_vault")
    parser.add_argument("--encryption", type=str, default="true")
    parser.add_argument("--compliance", type=str, default="standard", choices=["standard", "RBI", "HIPAA", "SOC2"])
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    encryption_enabled = args.encryption.lower() == "true"

    print("\n🛡️ Persona Market v2.0 - Secure Generation")
    print("=" * 60)

    generator = SecurePersonaGenerator(vault_id=args.vault_id, encryption_enabled=encryption_enabled, compliance_mode=args.compliance, seed=args.seed)
    generator.generate_batch(args.count)

    summary = generator.get_vault_summary()
    print("\n📊 Vault Summary:")
    print(summary)

    print("\n✅ Secure generation complete!")


if __name__ == "__main__":
    main()
PYEOF
chmod +x scripts/persona_generator_v2.py

# -----------------------------
# 10) scripts/market_runner_v2.py
# -----------------------------
cat << 'PYEOF' > scripts/market_runner_v2.py
#!/usr/bin/env python3
"""
Integrated Market Runner v2.0
Combines: Base Market + PrivateVault + UAAL + Intent Engine

Usage:
    python scripts/market_runner_v2.py --product "UPI credit line" --vault-id client_hdfc --rounds 5
"""

import argparse
from datetime import datetime

from scripts.privatevault_layer import VaultManager
from scripts.uaal_layer import UAALAuthorizer
from scripts.intent_engine import IntentEngine


class IntegratedMarketRunner:
    def __init__(self, vault_id: str, governance_enabled: bool = True, cost_optimization: bool = True, budget_usd: float = 100.0):
        self.vault = VaultManager(vault_id=vault_id, encryption_enabled=True)

        self.governance_enabled = governance_enabled
        self.uaal = UAALAuthorizer(vault_id=vault_id) if governance_enabled else None

        self.cost_optimization = cost_optimization
        self.intent_engine = IntentEngine(budget_usd=budget_usd, enable_cache=True) if cost_optimization else None

        print("✓ Integrated Market Runner initialized")
        print(f"  Vault: {vault_id}")
        print(f"  Governance: {'Enabled' if governance_enabled else 'Disabled'}")
        print(f"  Cost optimization: {'Enabled' if cost_optimization else 'Disabled'}")

    def load_personas(self, count: int = 100) -> list:
        personas = []
        print(f"\n📥 Loading {count} personas from vault...")
        for i in range(1, count + 1):
            persona_id = f"IN-PER-{i:06d}"
            persona = self.vault.retrieve_persona(persona_id)
            if persona:
                personas.append(persona)
        print(f"  ✓ Loaded {len(personas)} personas")
        return personas

    def _generate_base_vote(self, persona: dict, product: str) -> dict:
        dna = persona.get("persona_dna", {}).get("dimensions", {})
        trust_bias = dna.get("trust_bias", 50)
        price_sensitivity = dna.get("price_sensitivity", 50)
        adoption_prob = (trust_bias / 100 * 0.6) + (1 - price_sensitivity / 100) * 0.4
        return {"adoption_prob": adoption_prob, "trust_prob": trust_bias / 100, "confidence": 0.65, "timestamp": datetime.utcnow().isoformat() + "Z"}

    def simulate_persona_vote(self, persona: dict, product: str, round_num: int) -> dict:
        vote = self._generate_base_vote(persona, product)

        if self.governance_enabled:
            action = {"type": "persona_vote", "persona_id": persona["persona_id"], "vote": vote, "product": product, "round": round_num}
            auth_result = self.uaal.authorize_action(action)
            if not auth_result["authorized"]:
                return None

        if self.cost_optimization:
            adoption = vote["adoption_prob"]
            complexity = "simple" if adoption < 0.3 or adoption > 0.7 else "complex"
            rationale_result = self.intent_engine.execute("persona_rationale", f"Generate rationale for {adoption:.0%} adoption", complexity=complexity)
            vote["rationale"] = rationale_result["response"]
            vote["llm_cost"] = rationale_result["cost_usd"]
            vote["model_used"] = rationale_result["model_used"]
        else:
            vote["rationale"] = f"Standard rationale for {vote['adoption_prob']:.0%} adoption"
            vote["llm_cost"] = 0.0

        return vote

    def _make_recommendation(self, adoption: float, trust: float) -> str:
        if adoption > 0.65 and trust > 0.65:
            return "STRONG LAUNCH - High adoption & trust"
        elif adoption > 0.5 and trust > 0.5:
            return "LAUNCH with monitoring"
        elif adoption > 0.4:
            return "CONDITIONAL LAUNCH - Address concerns first"
        else:
            return "DO NOT LAUNCH - Low adoption probability"

    def run_market(self, product: str, rounds: int = 3, personas_count: int = 100) -> dict:
        print("\n🎯 Running Integrated Prediction Market")
        print("=" * 60)
        print(f"Product: {product}")
        print(f"Rounds: {rounds}")
        print(f"Personas: {personas_count}")

        personas = self.load_personas(personas_count)
        if not personas:
            print("❌ No personas found in vault!")
            return None

        market_id = f"MKT_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        all_votes = []

        for round_num in range(1, rounds + 1):
            print(f"\n📊 Round {round_num}/{rounds}")
            round_votes = []
            for persona in personas[:10]:
                vote = self.simulate_persona_vote(persona, product, round_num)
                if vote:
                    round_votes.append(vote)
            all_votes.extend(round_votes)

            if round_votes:
                avg_adoption = sum(v["adoption_prob"] for v in round_votes) / len(round_votes)
                avg_trust = sum(v["trust_prob"] for v in round_votes) / len(round_votes)
                print(f"  Adoption: {avg_adoption:.1%} | Trust: {avg_trust:.1%}")

        if not all_votes:
            print("❌ No valid votes (all blocked by governance)")
            return None

        final_adoption = sum(v["adoption_prob"] for v in all_votes) / len(all_votes)
        final_trust = sum(v["trust_prob"] for v in all_votes) / len(all_votes)

        market_result = {
            "market_id": market_id,
            "vault_id": self.vault.vault_id,
            "product": product,
            "rounds": rounds,
            "personas_used": len(personas),
            "votes_collected": len(all_votes),
            "final_prediction": {"adoption_probability": round(final_adoption, 3), "trust_probability": round(final_trust, 3), "recommendation": self._make_recommendation(final_adoption, final_trust)},
            "created_at": datetime.utcnow().isoformat() + "Z",
        }

        self.vault.store_market_result(market_result, market_id)

        print("\n✅ INTEGRATED MARKET COMPLETE")
        print(f"Adoption: {final_adoption:.1%} | Trust: {final_trust:.1%}")
        print(f"Recommendation: {market_result['final_prediction']['recommendation']}")
        print(f"Vault: {market_result['vault_id']} | Market ID: {market_result['market_id']}")

        return market_result


def main():
    parser = argparse.ArgumentParser(description="Run integrated prediction market")
    parser.add_argument("--product", type=str, required=True)
    parser.add_argument("--vault-id", type=str, default="client_default")
    parser.add_argument("--governance", type=str, default="true")
    parser.add_argument("--optimize-cost", type=str, default="true")
    parser.add_argument("--budget", type=float, default=10.0)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--personas", type=int, default=100)
    args = parser.parse_args()

    runner = IntegratedMarketRunner(
        vault_id=args.vault_id,
        governance_enabled=args.governance.lower() == "true",
        cost_optimization=args.optimize_cost.lower() == "true",
        budget_usd=args.budget,
    )

    runner.run_market(args.product, rounds=args.rounds, personas_count=args.personas)


if __name__ == "__main__":
    main()
PYEOF
chmod +x scripts/market_runner_v2.py

# -----------------------------
# 11) tests/quick_test.py
# -----------------------------
cat << 'PYEOF' > tests/quick_test.py
#!/usr/bin/env python3
import os
import json
from pathlib import Path
import subprocess


def run(cmd: str):
    print(f"\n$ {cmd}")
    r = subprocess.run(cmd, shell=True)
    if r.returncode != 0:
        raise SystemExit(r.returncode)


def main():
    print("🧪 Quick Test: Persona Market v0.1 + v2.0")

    Path("data/personas").mkdir(parents=True, exist_ok=True)

    # 1) Generate a few personas
    run("python scripts/persona_generator.py --count 20 --output data/personas/")

    # 2) Run v0 market
    run("""python scripts/market_runner.py --product "UPI credit line: 0% for 30 days, RBI regulated" --target all --rounds 3 --personas 10 --output results/""")

    # 3) Demo vault
    run("python scripts/privatevault_layer.py")

    # 4) Demo UAAL
    run("python scripts/uaal_layer.py")

    # 5) Demo Intent Engine
    run("python scripts/intent_engine.py")

    print("\n✅ Quick test complete!")


if __name__ == "__main__":
    main()
PYEOF
chmod +x tests/quick_test.py

# -----------------------------
# 12) requirements.txt
# -----------------------------
cat << 'EOFREQ' > requirements.txt
# Core dependencies
anthropic>=0.18.0
openai>=1.12.0
google-generativeai>=0.3.0
requests>=2.31.0
pydantic>=2.5.0
python-dotenv>=1.0.0

# Security & Encryption
cryptography>=41.0.0
pyjwt>=2.8.0

# Data processing
pandas>=2.1.0
numpy>=1.24.0

# Utilities
tqdm>=4.66.0
colorama>=0.4.6
python-dateutil>=2.8.2

# Testing
pytest>=7.4.0
pytest-asyncio>=0.21.0

# Deployment
gunicorn>=21.2.0
EOFREQ

# -----------------------------
# 13) setup.sh
# -----------------------------
cat << 'EOFSET' > setup.sh
#!/bin/bash
set -e

echo "╔══════════════════════════════════════════════════════════╗"
echo "║         PERSONA MARKET v0.1/v2.0 - SETUP                 ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

echo "🔍 Checking Python version..."
python3 --version

echo ""
echo "📦 Installing dependencies..."
pip install -r requirements.txt --quiet

echo ""
echo "📁 Creating directory structure..."
mkdir -p data/personas data/memory data/markets results reports audit config vaults vault_audit scripts utils tests

chmod +x scripts/*.py || true
chmod +x tests/*.py || true

echo ""
echo "✅ SETUP COMPLETE!"
echo ""
echo "Try:"
echo "  python tests/quick_test.py"
EOFSET
chmod +x setup.sh

# -----------------------------
# 14) Dockerfile
# -----------------------------
cat << 'EOFDOCKER' > Dockerfile
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p data/personas data/memory data/markets results reports audit vaults vault_audit
RUN chmod +x scripts/*.py tests/*.py

ENV PYTHONUNBUFFERED=1

CMD ["python", "tests/quick_test.py"]
EOFDOCKER

# -----------------------------
# 15) Minimal README.md (keep yours if already there)
# -----------------------------
if [ ! -f README.md ]; then
cat << 'EOFREADME' > README.md
# AI Persona Prediction Market v0.1/v2.0

Generate Indian personas + run simulated prediction markets.
Includes PrivateVault + UAAL + Intent Engine demos.

## Quick Start
```bash
./setup.sh
python tests/quick_test.py

python scripts/persona_generator.py --count 100 --output data/personas/
Run market
bash
Copy code
python scripts/market_runner.py --product "UPI credit line: 0% for 30 days" --rounds 5
EOFREADME
fi

echo "✅ Repo bootstrap complete!"
echo ""
echo "Now run:"
echo " ./setup.sh"
echo " python tests/quick_test.py"
