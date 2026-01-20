from __future__ import annotations

from typing import Dict, Any
import random

from src.linguistics.slang import REGIONAL_SLANG


def apply_linguistic_nuance(
    text: str,
    persona: Dict[str, Any],
    seed: int | None = 42
) -> Dict[str, Any]:
    """
    Adds India-first linguistic nuance into persona response.
    - local_slang_weight: 0.0 -> 1.0
    - region: delhi/mumbai/chennai/tier2
    """
    if seed is not None:
        random.seed(seed)

    region = (persona.get("region") or "tier2").lower()
    slang_weight = float(persona.get("local_slang_weight", 0.5))

    pack = REGIONAL_SLANG.get(region, REGIONAL_SLANG["tier2"])
    fillers = pack["filler"]

    # choose injection intensity
    if slang_weight <= 0.15:
        injected = text
        style = "neutral"
    elif slang_weight <= 0.45:
        injected = f"{random.choice(fillers).capitalize()}, {text}"
        style = "light_slang"
    elif slang_weight <= 0.75:
        injected = f"{random.choice(fillers).capitalize()}... {text} {random.choice(fillers)}."
        style = "strong_slang"
    else:
        injected = f"{random.choice(fillers).capitalize()}! {text} ({random.choice(fillers)} vibes)."
        style = "very_strong_slang"

    return {
        "original": text,
        "nuanced": injected,
        "meta": {
            "region": region,
            "local_slang_weight": slang_weight,
            "style": style
        }
    }


def persona_copy_feedback(ad_copy: str, persona: Dict[str, Any]) -> Dict[str, Any]:
    """
    Gives persona-style critique for ad copy.
    Enterprise value: pre-test marketing copy for cultural mismatch.
    """
    # naive rules (later replace with LLM)
    too_corporate = any(word in ad_copy.lower() for word in ["synergy", "leverage", "premium solution", "robust"])

    base = "This feels okay."
    if too_corporate:
        base = "This sounds too corporate. I wouldn't trust this easily."

    return apply_linguistic_nuance(base, persona)
