"""
Open Persona Specification (OPS) v1.0 Schema
Pydantic models for standardized persona definitions
"""

from typing import Dict, List, Optional, Any, Literal
from pydantic import BaseModel, Field
from datetime import datetime


class OPSDemographics(BaseModel):
    """Demographics following OPS standard"""
    age: int = Field(..., ge=0, le=120)
    gender: str
    location: Dict[str, str]  # country, state, city, tier
    income: Dict[str, Any]  # monthly, band, primary_earner
    education: str
    occupation: str
    industry: str


class OPSPsychographics(BaseModel):
    """Psychological traits following OPS standard"""
    personality: Dict[str, int]  # big_five traits
    values: Dict[str, int]  # cultural values
    decision_style: Dict[str, int]  # impulsiveness, risk_tolerance
    trust: Dict[str, int]  # trust_bias, fear_of_scams


class OPSProfile(BaseModel):
    """Profile section of OPS persona"""
    role: str = Field(..., description="Primary role/archetype")
    demographics: OPSDemographics
    psychographics: OPSPsychographics


class OPSDNA(BaseModel):
    """Behavior DNA dimensions"""
    trust_bias: int = Field(..., ge=0, le=100)
    skepticism_index: int = Field(..., ge=0, le=100)
    price_sensitivity: int = Field(..., ge=0, le=100)
    status_drive: int = Field(..., ge=0, le=100)
    convenience_drive: int = Field(..., ge=0, le=100)
    brand_loyalty: int = Field(..., ge=0, le=100)
    ad_susceptibility: int = Field(..., ge=0, le=100)
    switching_likelihood: int = Field(..., ge=0, le=100)
    fingerprint: str


class OPSPatterns(BaseModel):
    """Behavioral patterns"""
    commerce: Dict[str, Any]  # purchase freq, marketplaces
    payments: Dict[str, Any]  # payment modes, cod, credit
    devices: Dict[str, Any]  # phone, network, data
    content: Dict[str, Any]  # platforms, ad_tolerance


class OPSBehavior(BaseModel):
    """Behavior section of OPS persona"""
    dna: OPSDNA
    patterns: OPSPatterns


class OPSBeliefs(BaseModel):
    """Cognitive beliefs and mental models"""
    trust_in_institutions: int = Field(..., ge=0, le=100)
    fear_of_scams: int = Field(..., ge=0, le=100)
    status_sensitivity: int = Field(..., ge=0, le=100)
    family_approval_sensitivity: int = Field(..., ge=0, le=100)
    deal_seeking: int = Field(..., ge=0, le=100)
    privacy_concern: int = Field(..., ge=0, le=100)


class OPSCognition(BaseModel):
    """Cognition section of OPS persona"""
    beliefs: OPSBeliefs
    decision_making: Dict[str, Any]  # style, update_rate
    voice: Dict[str, Any]  # tone, register, slang


class OPSGoals(BaseModel):
    """Goals and pain points"""
    top_goals: List[str]
    top_pains: List[str]
    category_interests: Dict[str, int]


class OPSSignals(BaseModel):
    """Observable signals for validation"""
    sample_phrases: List[str]
    voting_behavior: Dict[str, Any]
    confidence_style: str


class OPSMetadata(BaseModel):
    """Metadata for tracking"""
    source: str = "aipersona"
    source_version: str
    generated_at: datetime
    generation_seed: int
    quality_score: float = Field(..., ge=0.0, le=1.0)
    tags: List[str]


class OPSPersona(BaseModel):
    """
    Complete OPS v1.0 Persona
    Compatible across: Chat agents, Forecasting, Analytics, RAG
    """
    ops_version: Literal["1.0"] = "1.0"
    persona_id: str = Field(..., pattern=r"^[A-Z]{2}-PER-\d{6}$")
    profile: OPSProfile
    behavior: OPSBehavior
    cognition: OPSCognition
    goals: OPSGoals
    signals: OPSSignals
    metadata: OPSMetadata

    class Config:
        schema_extra = {
            "example": {
                "ops_version": "1.0",
                "persona_id": "IN-PER-000001",
                "profile": {
                    "role": "Urban Tech Professional",
                    "demographics": {
                        "age": 32,
                        "gender": "male",
                        "location": {
                            "country": "India",
                            "state": "Maharashtra",
                            "city": "Mumbai",
                            "tier": "tier_1"
                        },
                        "income": {
                            "monthly": 85000,
                            "band": "upper_mid",
                            "primary_earner": True
                        },
                        "education": "Bachelors",
                        "occupation": "Software Engineer",
                        "industry": "Technology"
                    },
                    "psychographics": {
                        "personality": {
                            "openness": 75,
                            "conscientiousness": 70,
                            "extraversion": 55,
                            "agreeableness": 65,
                            "neuroticism": 40
                        },
                        "values": {
                            "trust_in_institutions": 60,
                            "family_orientation": 75,
                            "status_sensitivity": 55
                        },
                        "decision_style": {
                            "impulsiveness": 35,
                            "risk_tolerance": 65,
                            "need_for_social_proof": 50
                        },
                        "trust": {
                            "trust_bias": 65,
                            "fear_of_scams": 45
                        }
                    }
                },
                "behavior": {
                    "dna": {
                        "trust_bias": 65,
                        "skepticism_index": 45,
                        "price_sensitivity": 60,
                        "status_drive": 55,
                        "convenience_drive": 80,
                        "brand_loyalty": 70,
                        "ad_susceptibility": 40,
                        "switching_likelihood": 45,
                        "fingerprint": "dna:abc123def456"
                    },
                    "patterns": {
                        "commerce": {
                            "online_frequency": "weekly",
                            "preferred_marketplaces": ["Amazon.in", "Flipkart"]
                        },
                        "payments": {
                            "preferred_modes": ["upi", "card"],
                            "cod_preference": 20
                        },
                        "devices": {
                            "phone_os": "android",
                            "network": "4g"
                        },
                        "content": {
                            "platforms": ["Instagram", "YouTube"],
                            "ad_tolerance": 45
                        }
                    }
                },
                "cognition": {
                    "beliefs": {
                        "trust_in_institutions": 60,
                        "fear_of_scams": 45,
                        "status_sensitivity": 55,
                        "family_approval_sensitivity": 65,
                        "deal_seeking": 70,
                        "privacy_concern": 60
                    },
                    "decision_making": {
                        "style": "analytical",
                        "belief_update_rate": 0.35
                    },
                    "voice": {
                        "tone": "casual_confident",
                        "register": "hinglish",
                        "emoji_frequency": "medium"
                    }
                },
                "goals": {
                    "top_goals": ["Career growth", "Financial security"],
                    "top_pains": ["Time constraints", "Information overload"],
                    "category_interests": {
                        "fintech": 85,
                        "ecommerce": 70,
                        "entertainment": 60
                    }
                },
                "signals": {
                    "sample_phrases": ["Sounds good", "Let me check"],
                    "voting_behavior": {
                        "role": "swing",
                        "susceptible_to_debate": 60
                    },
                    "confidence_style": "moderate"
                },
                "metadata": {
                    "source": "aipersona",
                    "source_version": "0.1",
                    "generated_at": "2026-01-25T00:00:00Z",
                    "generation_seed": 12345,
                    "quality_score": 0.87,
                    "tags": ["tier_1", "technology", "metro"]
                }
            }
        }
