"""
Persona Engine
Production-level persona generation with proper error handling, logging, and validation

Key Features:
- Type-safe persona generation
- Data validation at every step
- Comprehensive error handling
- Logging for debugging
- Configurable and testable
- DNA fingerprint uniqueness
- Quality scoring
"""

import json
import random
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict

from .config import get_config
from .logger import get_logger, LogContext
from .exceptions import (
    PersonaGenerationError,
    PersonaDuplicateError,
    PersonaValidationError,
    handle_error
)

# Import existing data
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from utils.indian_data import (
    get_random_city, get_random_name, get_slang_for_persona,
    get_sample_phrases, INCOME_BANDS, OCCUPATIONS, CATEGORY_INTERESTS,
    COMMON_PAIN_POINTS, COMMON_GOALS, INDIAN_BRANDS, PHONE_MODELS
)

logger = get_logger(__name__)


@dataclass
class PersonaDNA:
    """Persona DNA fingerprint"""
    trust_bias: int
    skepticism_index: int
    price_sensitivity: int
    status_drive: int
    convenience_drive: int
    brand_loyalty: int
    ad_susceptibility: int
    switching_likelihood: int
    fingerprint: str
    version: str = "0.1"

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class GenerationStats:
    """Statistics for persona generation batch"""
    total_requested: int
    total_generated: int
    duplicates_rejected: int
    validation_failures: int
    avg_quality_score: float
    generation_time_seconds: float


class PersonaEngine:
    """
    Production-level persona generation engine

    Usage:
        engine = PersonaEngine(seed=42)
        personas = engine.generate_batch(100)
        engine.save_batch(personas, "data/personas/")

    Features:
        - Configurable via config.yaml
        - Type-safe with dataclasses
        - Comprehensive logging
        - Error handling and retry logic
        - DNA fingerprint uniqueness
        - Quality validation
    """

    def __init__(
        self,
        seed: Optional[int] = None,
        config_path: Optional[str] = None
    ):
        """
        Initialize persona engine

        Args:
            seed: Random seed for reproducibility (None for random)
            config_path: Path to config.yaml (None for default)
        """
        self.config = get_config() if config_path is None else ConfigLoader.load(config_path)
        self.seed = seed or self.config.persona_generation.seed or random.randint(1000, 999999)

        random.seed(self.seed)

        self.generated_fingerprints = set()
        self.persona_count = 0

        logger.info(
            f"PersonaEngine initialized",
            extra={"seed": self.seed, "schema_version": self.config.persona_generation.schema_version}
        )

    def generate_dna_fingerprint(self, dimensions: Dict[str, int]) -> str:
        """
        Generate unique DNA fingerprint

        Args:
            dimensions: DNA dimension values

        Returns:
            DNA fingerprint string

        Raises:
            PersonaDuplicateError: If max duplicates exceeded
        """
        dim_str = json.dumps(dimensions, sort_keys=True)
        fingerprint = "dna:" + hashlib.md5(dim_str.encode()).hexdigest()[:12]

        # Check uniqueness
        max_attempts = self.config.persona_generation.dna["max_duplicates"]
        attempts = 0

        while fingerprint in self.generated_fingerprints and attempts < max_attempts:
            # Slightly modify dimensions to get new fingerprint
            dimensions["trust_bias"] = random.randint(20, 90)
            dim_str = json.dumps(dimensions, sort_keys=True)
            fingerprint = "dna:" + hashlib.md5(dim_str.encode()).hexdigest()[:12]
            attempts += 1

        if attempts >= max_attempts:
            raise PersonaDuplicateError(
                f"Failed to generate unique fingerprint after {max_attempts} attempts",
                fingerprint=fingerprint
            )

        self.generated_fingerprints.add(fingerprint)
        return fingerprint

    def generate_persona_dna(self) -> PersonaDNA:
        """
        Generate persona DNA with behavioral dimensions

        Returns:
            PersonaDNA object

        Raises:
            PersonaDuplicateError: If fingerprint generation fails
        """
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

        try:
            fingerprint = self.generate_dna_fingerprint(dimensions)
        except PersonaDuplicateError as e:
            logger.warning(f"Duplicate fingerprint detected: {e.fingerprint}")
            raise

        return PersonaDNA(**dimensions, fingerprint=fingerprint)

    def select_tier_and_city(self) -> Tuple[str, str, Dict]:
        """
        Select city tier and city based on distribution

        Returns:
            Tuple of (tier, city_name, city_data)
        """
        dist = self.config.persona_generation.tier_distribution
        tiers = list(dist.keys())
        weights = list(dist.values())

        tier = random.choices(tiers, weights=weights)[0]
        city_name, city_data = get_random_city(tier)

        return tier, city_name, city_data

    def generate_income(self, tier: str, occupation: str) -> Dict[str, Any]:
        """
        Generate income based on tier and occupation

        Args:
            tier: City tier (tier_1, tier_2, tier_3)
            occupation: Occupation type

        Returns:
            Income dictionary
        """
        # Tier-based weights
        if tier == "tier_1":
            weights = {
                "low": 0.10, "lower_mid": 0.20, "mid": 0.35,
                "upper_mid": 0.25, "high": 0.08, "ultra_high": 0.02
            }
        elif tier == "tier_2":
            weights = {
                "low": 0.15, "lower_mid": 0.30, "mid": 0.35,
                "upper_mid": 0.15, "high": 0.04, "ultra_high": 0.01
            }
        else:
            weights = {
                "low": 0.25, "lower_mid": 0.40, "mid": 0.25,
                "upper_mid": 0.08, "high": 0.02, "ultra_high": 0.00
            }

        # Occupation adjustment
        if "Engineer" in occupation or "Manager" in occupation:
            weights["upper_mid"] += 0.15
            weights["low"] = max(0, weights["low"] - 0.10)

        # Select band
        band = random.choices(list(weights.keys()), weights=list(weights.values()))[0]
        mn, mx = INCOME_BANDS[band]

        household = random.randint(mn, mx)
        personal = int(household * random.uniform(0.60, 0.90))

        return {
            "monthly_household_income_inr": household,
            "personal_income_inr": personal,
            "income_band": band,
            "primary_earner": random.random() < 0.7
        }

    def generate_india_traits(self, tier: str) -> Dict[str, int]:
        """
        Generate India-specific psychological traits

        Args:
            tier: City tier

        Returns:
            India-specific traits dictionary
        """
        traits = {
            "trust_in_institutions": random.randint(40, 80),
            "fear_of_scams": random.randint(35, 85),
            "status_sensitivity": random.randint(30, 80),
            "family_approval_sensitivity": random.randint(20, 90),
            "deal_seeking": random.randint(40, 90),
            "privacy_concern": random.randint(30, 80),
        }

        # Tier-based adjustments
        if tier == "tier_3":
            traits["fear_of_scams"] += 15
            traits["trust_in_institutions"] -= 10
        elif tier == "tier_1":
            traits["privacy_concern"] += 10

        # Clip to [0, 100]
        return {k: max(0, min(100, v)) for k, v in traits.items()}

    def determine_persona_type(self, dna: PersonaDNA, psychology: Dict) -> str:
        """Determine persona archetype"""
        if dna.trust_bias < 40:
            return "skeptical"
        elif dna.trust_bias > 70:
            return "optimistic"
        elif dna.status_drive > 70:
            return "metro_tech"
        elif psychology["india_specific_traits"]["family_approval_sensitivity"] > 70:
            return "conservative"
        else:
            return "casual"

    def generate_voice(self, persona_type: str, tier: str) -> Dict[str, Any]:
        """Generate voice/communication style"""
        return {
            "tone": random.choice(["casual_confident", "formal", "friendly", "skeptical", "enthusiastic"]),
            "register": "hinglish" if tier in ["tier_1", "tier_2"] else "hindi",
            "slang": get_slang_for_persona(persona_type),
            "emoji_frequency": random.choice(["none", "low", "medium", "high"]),
            "writing_quirks": {
                "uses_short_sentences": random.random() < 0.6,
                "uses_questions": random.random() < 0.5,
                "uses_caps_for_emphasis": random.random() < 0.3,
            },
            "sample_phrases": get_sample_phrases(persona_type)
        }

    def generate_pains_and_goals(self, tier: str, occupation: str) -> Dict[str, Any]:
        """Generate pain points and goals"""
        seg = "tier_1_metro" if tier == "tier_1" else tier if tier in ["tier_2", "tier_3"] else "tier_1_metro"
        pains = random.sample(
            COMMON_PAIN_POINTS.get(seg, COMMON_PAIN_POINTS["tier_1_metro"]),
            min(3, len(COMMON_PAIN_POINTS.get(seg, ["General pain"])))
        )

        goal_key = random.choice(list(COMMON_GOALS.keys()))
        goals = random.sample(COMMON_GOALS[goal_key], min(2, len(COMMON_GOALS[goal_key])))

        category_interest = {c: random.randint(10, 95) for c in CATEGORY_INTERESTS}

        return {
            "top_pains": pains,
            "top_goals": goals,
            "category_interest": category_interest
        }

    def calculate_quality_score(self, persona: Dict) -> float:
        """
        Calculate persona quality score

        Checks:
        - Data completeness
        - Value validity
        - Logical consistency
        """
        score = 1.0

        # Check required fields
        required_fields = ["persona_id", "identity", "psychology", "behavior", "persona_dna"]
        for field in required_fields:
            if field not in persona or not persona[field]:
                score -= 0.2

        # Check DNA fingerprint uniqueness
        if persona.get("persona_dna", {}).get("fingerprint") not in self.generated_fingerprints:
            score -= 0.1

        # Check value ranges
        dna = persona.get("persona_dna", {}).get("dimensions", {})
        for key, value in dna.items():
            if not (0 <= value <= 100):
                score -= 0.05

        # Ensure within configured bounds
        qual_conf = self.config.persona_generation.quality
        score = max(qual_conf["min_score"], min(qual_conf["max_score"], score))

        return round(score, 3)

    def validate_persona(self, persona: Dict) -> None:
        """
        Validate persona data

        Args:
            persona: Persona dictionary

        Raises:
            PersonaValidationError: If validation fails
        """
        # Check required top-level keys
        required_keys = ["persona_id", "identity", "psychology", "behavior", "persona_dna"]
        for key in required_keys:
            if key not in persona:
                raise PersonaValidationError(
                    f"Missing required key: {key}",
                    persona_id=persona.get("persona_id", "UNKNOWN")
                )

        # Check persona ID format
        pid = persona.get("persona_id", "")
        if not pid.startswith("IN-PER-"):
            raise PersonaValidationError(
                f"Invalid persona ID format: {pid}",
                persona_id=pid
            )

        # Check quality score
        quality = persona.get("debug", {}).get("generation", {}).get("quality_score", 0)
        min_qual = self.config.persona_generation.quality["min_score"]
        if quality < min_qual:
            raise PersonaValidationError(
                f"Quality score {quality} below minimum {min_qual}",
                persona_id=pid,
                quality_score=quality
            )

    def generate_one_persona(self, persona_id: int) -> Dict[str, Any]:
        """
        Generate a single persona

        Args:
            persona_id: Numeric persona ID

        Returns:
            Complete persona dictionary

        Raises:
            PersonaGenerationError: If generation fails
        """
        try:
            # LogContext removed - conflicts with Python logging reserved keywords
            logger.debug(f"Generating persona IN-PER-{persona_id:06d}")

            # Select location
            tier, city_name, city_data = self.select_tier_and_city()

            # Demographics
            gender = random.choice(["male", "female"])
            age = random.randint(18, 65)
            region = random.choice(list(city_data["languages"]))
            full_name, nickname = get_random_name(gender, region)

            # Occupation
            industry = random.choice(list(OCCUPATIONS.keys()))
            occupation = random.choice(OCCUPATIONS[industry])

            # Income
            income = self.generate_income(tier, occupation)

            # Psychology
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

            # DNA
            dna = self.generate_persona_dna()
            persona_type = self.determine_persona_type(dna, psychology)

            # Voice
            voice = self.generate_voice(persona_type, tier)

            # Pains & Goals
            pains_goals = self.generate_pains_and_goals(tier, occupation)

            # Build persona
            now = datetime.utcnow().isoformat() + "Z"
            pid = f"IN-PER-{persona_id:06d}"

            persona = {
                "schema_version": self.config.persona_generation.schema_version,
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
                    "language": {
                        "primary": city_data["languages"][0],
                        "secondary": city_data["languages"][1:],
                        "written_style": voice["register"]
                    },
                    "education": {
                        "highest_level": random.choice(["high_school", "bachelors", "masters", "diploma"]),
                        "field": industry
                    },
                    "employment": {
                        "occupation": occupation,
                        "industry": industry,
                        "job_stability": random.choice(["high", "medium", "low"]),
                        "work_mode": random.choice(["office", "hybrid", "remote"])
                    },
                    "income": income,
                    "household": {
                        "household_type": random.choice(["nuclear", "joint"]),
                        "dependents_count": random.randint(0, 3),
                        "decision_maker": random.choice(["self", "spouse", "family_consensus"]),
                        "financial_responsibility": random.choice(["low", "medium", "high"])
                    }
                },
                "psychology": psychology,
                "behavior": {
                    "commerce": {
                        "online_purchase_frequency": random.choice(["daily", "weekly", "monthly", "quarterly", "rarely"]),
                        "preferred_marketplaces": random.sample(INDIAN_BRANDS["ecommerce"], min(random.randint(2, 4), len(INDIAN_BRANDS["ecommerce"]))),
                        "returns_behavior": random.choice(["never", "rare", "moderate", "frequent"]),
                        "brand_loyalty": random.randint(20, 90),
                        "price_sensitivity": dna.price_sensitivity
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
                        "data_pack_gb_per_day": round(random.uniform(1.0, 3.0), 2),
                    },
                    "content": {
                        "primary_platforms": random.sample(INDIAN_BRANDS["social"], min(random.randint(2, 4), len(INDIAN_BRANDS["social"]))),
                        "ad_tolerance": random.randint(20, 70),
                        "influencer_susceptibility": dna.ad_susceptibility
                    }
                },
                "pains_and_goals": pains_goals,
                "voice": voice,
                "contradictions": [],
                "persona_dna": {
                    "dna_version": dna.version,
                    "fingerprint": dna.fingerprint,
                    "dimensions": {
                        "trust_bias": dna.trust_bias,
                        "skepticism_index": dna.skepticism_index,
                        "price_sensitivity": dna.price_sensitivity,
                        "status_drive": dna.status_drive,
                        "convenience_drive": dna.convenience_drive,
                        "brand_loyalty": dna.brand_loyalty,
                        "ad_susceptibility": dna.ad_susceptibility,
                        "switching_likelihood": dna.switching_likelihood,
                    }
                },
                "market_profile": {
                    "default_role": "swing",
                    "vote_weight": 1.0,
                    "confidence_style": "moderate",
                    "susceptible_to_debate": random.randint(30, 80),
                    "belief_update_rate": round(random.uniform(0.15, 0.65), 3),
                    "voting_rules": {
                        "min_confidence_to_vote": 0.25,
                        "max_confidence": 0.95
                    }
                },
                "guardrails": {
                    "disallowed_outputs": ["hate", "explicit_sexual_content", "instructions_for_illegal_activity"],
                    "content_policy_mode": "safe_india_consumer"
                },
                "debug": {
                    "generation": {
                        "seed": self.seed + persona_id,
                        "quality_score": 0.0  # Will be calculated below
                    },
                    "tags": [tier, city_data["state"].lower(), industry, persona_type]
                }
            }

            # Calculate and add quality score
            quality_score = self.calculate_quality_score(persona)
            persona["debug"]["generation"]["quality_score"] = quality_score

            # Validate
            self.validate_persona(persona)

            self.persona_count += 1
            return persona

        except Exception as e:
            handle_error(
            e, logger, "generate_persona",
            persona_id=persona_id,
            fatal=True
            )

    def generate_batch(
        self,
        count: int,
        start_id: int = 1
    ) -> Tuple[List[Dict[str, Any]], GenerationStats]:
        """
        Generate a batch of personas

        Args:
            count: Number of personas to generate
            start_id: Starting persona ID

        Returns:
            Tuple of (personas list, generation stats)

        Raises:
            PersonaGenerationError: If batch generation fails
        """
        import time
        start_time = time.time()

        logger.info(f"Starting batch generation: count={count}, start_id={start_id}, seed={self.seed}")

        personas = []
        duplicates = 0
        validation_failures = 0
        total_quality = 0.0

        for i in range(start_id, start_id + count):
            try:
                persona = self.generate_one_persona(i)
                personas.append(persona)
                total_quality += persona["debug"]["generation"]["quality_score"]

            except PersonaDuplicateError:
                duplicates += 1
                logger.warning(f"Duplicate persona rejected: ID {i}")
                continue

            except PersonaValidationError as e:
                validation_failures += 1
                logger.error(f"Persona validation failed: ID {i}, Error: {e}")
                continue

            except Exception as e:
                logger.error(f"Unexpected error generating persona {i}: {e}", exc_info=True)
                continue

        generation_time = time.time() - start_time

        stats = GenerationStats(
            total_requested=count,
            total_generated=len(personas),
            duplicates_rejected=duplicates,
            validation_failures=validation_failures,
            avg_quality_score=total_quality / len(personas) if personas else 0.0,
            generation_time_seconds=round(generation_time, 2)
        )

        logger.info(
            f"Batch generation complete: {stats.total_generated}/{stats.total_requested} personas, "
            f"avg_quality={stats.avg_quality_score:.3f}, time={stats.generation_time_seconds}s"
        )

        return personas, stats

    def save_batch(
        self,
        personas: List[Dict[str, Any]],
        output_dir: str
    ) -> None:
        """
        Save persona batch to disk

        Args:
            personas: List of persona dictionaries
            output_dir: Output directory path

        Raises:
            OSError: If file save fails
        """
        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)

        logger.info(f"Saving {len(personas)} personas to {output_dir}")

        for persona in personas:
            filename = f"{persona['persona_id']}.json"
            filepath = out_path / filename

            try:
                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump(persona, f, indent=2, ensure_ascii=False)
            except Exception as e:
                logger.error(f"Failed to save persona {persona['persona_id']}: {e}")
                raise

        # Save batch summary
        summary = {
            "total_personas": len(personas),
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "seed": self.seed,
            "schema_version": self.config.persona_generation.schema_version
        }

        with open(out_path / "batch_summary.json", "w") as f:
            json.dump(summary, f, indent=2)

        logger.info(f"✅ Successfully saved {len(personas)} personas")
