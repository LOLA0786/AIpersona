"""
OPS Converter - Transform AIpersona format to OPS v1.0
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any
from .ops_schema import (
    OPSPersona, OPSProfile, OPSBehavior, OPSCognition,
    OPSGoals, OPSSignals, OPSMetadata,
    OPSDemographics, OPSPsychographics,
    OPSDNA, OPSPatterns, OPSBeliefs
)


class OPSConverter:
    """Convert AIpersona personas to OPS v1.0 format"""

    @staticmethod
    def aipersona_to_ops(persona: Dict[str, Any]) -> OPSPersona:
        """
        Convert AIpersona format to OPS format

        Args:
            persona: AIpersona format dict

        Returns:
            OPSPersona: Validated OPS v1.0 persona
        """
        identity = persona["identity"]
        psy = persona["psychology"]
        behavior = persona["behavior"]
        dna = persona["persona_dna"]["dimensions"]
        voice = persona["voice"]
        pains_goals = persona["pains_and_goals"]
        market_profile = persona["market_profile"]
        debug = persona["debug"]

        # Build OPS demographics
        demographics = OPSDemographics(
            age=identity["demographics"]["age"],
            gender=identity["demographics"]["gender"],
            location={
                "country": identity["geo"]["country"],
                "state": identity["geo"]["state"],
                "city": identity["geo"]["city"],
                "tier": identity["geo"]["city_tier"]
            },
            income={
                "monthly": identity["income"]["monthly_household_income_inr"],
                "band": identity["income"]["income_band"],
                "primary_earner": identity["income"]["primary_earner"]
            },
            education=identity["education"]["highest_level"],
            occupation=identity["employment"]["occupation"],
            industry=identity["employment"]["industry"]
        )

        # Build OPS psychographics
        psychographics = OPSPsychographics(
            personality=psy["big_five"],
            values=psy["india_specific_traits"],
            decision_style=psy["decision_style"],
            trust={
                "trust_bias": dna["trust_bias"],
                "fear_of_scams": psy["india_specific_traits"]["fear_of_scams"]
            }
        )

        # Build OPS profile
        profile = OPSProfile(
            role=OPSConverter._determine_role(persona),
            demographics=demographics,
            psychographics=psychographics
        )

        # Build OPS DNA
        ops_dna = OPSDNA(
            **dna,
            fingerprint=persona["persona_dna"]["fingerprint"]
        )

        # Build OPS patterns
        patterns = OPSPatterns(
            commerce={
                "online_frequency": behavior["commerce"]["online_purchase_frequency"],
                "preferred_marketplaces": behavior["commerce"]["preferred_marketplaces"],
                "brand_loyalty": behavior["commerce"]["brand_loyalty"],
                "price_sensitivity": behavior["commerce"]["price_sensitivity"]
            },
            payments={
                "preferred_modes": behavior["payments"]["preferred_payment_modes"],
                "cod_preference": behavior["payments"]["cod_preference"],
                "credit_usage": behavior["payments"]["credit_usage"],
                "emi_comfort": behavior["payments"]["emi_comfort"]
            },
            devices={
                "phone_os": behavior["devices"]["phone_os"],
                "phone_tier": behavior["devices"]["phone_tier"],
                "network": behavior["devices"]["network"],
                "data_pack": behavior["devices"]["data_pack_gb_per_day"]
            },
            content={
                "platforms": behavior["content"]["primary_platforms"],
                "ad_tolerance": behavior["content"]["ad_tolerance"],
                "influencer_susceptibility": behavior["content"]["influencer_susceptibility"]
            }
        )

        # Build OPS behavior
        ops_behavior = OPSBehavior(
            dna=ops_dna,
            patterns=patterns
        )

        # Build OPS beliefs
        beliefs = OPSBeliefs(**psy["india_specific_traits"])

        # Build OPS cognition
        cognition = OPSCognition(
            beliefs=beliefs,
            decision_making={
                "style": OPSConverter._determine_decision_style(psy),
                "belief_update_rate": market_profile["belief_update_rate"],
                "patience": psy["decision_style"]["patience_for_friction"],
                "social_proof_need": psy["decision_style"]["need_for_social_proof"]
            },
            voice={
                "tone": voice["tone"],
                "register": voice["register"],
                "slang": voice["slang"],
                "emoji_frequency": voice["emoji_frequency"],
                "writing_quirks": voice["writing_quirks"]
            }
        )

        # Build OPS goals
        goals = OPSGoals(
            top_goals=pains_goals["top_goals"],
            top_pains=pains_goals["top_pains"],
            category_interests=pains_goals["category_interest"]
        )

        # Build OPS signals
        signals = OPSSignals(
            sample_phrases=voice["sample_phrases"],
            voting_behavior={
                "role": market_profile["default_role"],
                "vote_weight": market_profile["vote_weight"],
                "confidence_style": market_profile["confidence_style"],
                "susceptible_to_debate": market_profile["susceptible_to_debate"]
            },
            confidence_style=market_profile["confidence_style"]
        )

        # Build OPS metadata
        metadata = OPSMetadata(
            source="aipersona",
            source_version=persona["schema_version"],
            generated_at=datetime.fromisoformat(persona["created_at"].replace("Z", "+00:00")),
            generation_seed=debug["generation"]["seed"],
            quality_score=debug["generation"]["quality_score"],
            tags=debug["tags"]
        )

        # Construct full OPS persona
        ops_persona = OPSPersona(
            ops_version="1.0",
            persona_id=persona["persona_id"],
            profile=profile,
            behavior=ops_behavior,
            cognition=cognition,
            goals=goals,
            signals=signals,
            metadata=metadata
        )

        return ops_persona

    @staticmethod
    def _determine_role(persona: Dict[str, Any]) -> str:
        """Determine primary role/archetype from persona data"""
        dna = persona["persona_dna"]["dimensions"]
        tier = persona["identity"]["geo"]["city_tier"]
        occupation = persona["identity"]["employment"]["occupation"]

        if tier == "tier_1" and "Engineer" in occupation:
            return "Urban Tech Professional"
        elif tier == "tier_1":
            return "Urban Professional"
        elif tier == "tier_2":
            return "Emerging City Resident"
        elif dna["status_drive"] > 70:
            return "Status Seeker"
        elif dna["price_sensitivity"] > 70:
            return "Value Hunter"
        elif dna["trust_bias"] < 40:
            return "Skeptical Consumer"
        else:
            return "Mainstream Consumer"

    @staticmethod
    def _determine_decision_style(psy: Dict[str, Any]) -> str:
        """Determine decision-making style from psychology"""
        decision = psy["decision_style"]

        if decision["impulsiveness"] > 60:
            return "impulsive"
        elif decision["risk_tolerance"] < 40:
            return "cautious"
        elif decision["need_for_social_proof"] > 70:
            return "social"
        elif psy["big_five"]["conscientiousness"] > 70:
            return "analytical"
        else:
            return "moderate"

    @staticmethod
    def batch_convert(personas_dir: Path, output_dir: Path) -> int:
        """
        Convert a batch of AIpersona personas to OPS format

        Args:
            personas_dir: Directory containing AIpersona JSON files
            output_dir: Directory to save OPS JSON files

        Returns:
            int: Number of personas converted
        """
        output_dir.mkdir(parents=True, exist_ok=True)

        count = 0
        for persona_file in personas_dir.glob("IN-PER-*.json"):
            with open(persona_file, "r", encoding="utf-8") as f:
                aip_persona = json.load(f)

            ops_persona = OPSConverter.aipersona_to_ops(aip_persona)

            output_file = output_dir / persona_file.name
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(
                    ops_persona.dict(),
                    f,
                    indent=2,
                    ensure_ascii=False,
                    default=str
                )

            count += 1

        return count

    @staticmethod
    def ops_to_json(ops_persona: OPSPersona, filepath: Path) -> None:
        """Save OPS persona to JSON file"""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(
                ops_persona.dict(),
                f,
                indent=2,
                ensure_ascii=False,
                default=str
            )
