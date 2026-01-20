from __future__ import annotations

from typing import Dict, Any, List
from dataclasses import dataclass
from datetime import datetime, timezone
import re
import statistics


NEGATIVE_WORDS = [
    "no", "not", "never", "can't", "cannot", "won't", "avoid", "risk",
    "bad", "terrible", "worst", "confusing", "scam", "fraud", "difficult",
    "too corporate", "doesn't make sense", "fake", "waste", "timepass",
]

POSITIVE_WORDS = [
    "yes", "good", "great", "amazing", "love", "like", "perfect", "awesome",
    "excellent", "works", "trust", "solid", "mast", "badiya", "semma",
]

HEDGE_WORDS = [
    "maybe", "perhaps", "somewhat", "kind of", "sort of", "might", "could",
]


def _count_hits(text: str, vocab: List[str]) -> int:
    t = text.lower()
    hits = 0
    for w in vocab:
        if w in t:
            hits += 1
    return hits


def agreeableness_index(text: str) -> float:
    """
    0 -> harsh/negative
    1 -> very agreeable/positive
    """
    t = text.strip()
    if not t:
        return 0.5

    pos = _count_hits(t, POSITIVE_WORDS)
    neg = _count_hits(t, NEGATIVE_WORDS)
    hedge = _count_hits(t, HEDGE_WORDS)

    # heuristic scoring
    score = 0.5
    score += 0.12 * pos
    score -= 0.18 * neg
    score += 0.05 * hedge  # hedging looks "safe agreeable"

    return max(0.0, min(1.0, score))


@dataclass
class DriftResult:
    agreeableness_mean: float
    agreeableness_std: float
    drift_score: float
    echo_chamber_risk: bool


def detect_drift(agent_outputs: Dict[str, Any], threshold: float = 0.72) -> Dict[str, Any]:
    """
    agent_outputs: {agent_id: {"text": "..."} } OR {agent_id: "..."}
    """
    scores = []
    for agent_id, val in agent_outputs.items():
        if isinstance(val, dict):
            text = str(val.get("text") or val.get("rationale") or "")
        else:
            text = str(val)
        scores.append(agreeableness_index(text))

    if not scores:
        scores = [0.5]

    mean = float(statistics.mean(scores))
    std = float(statistics.pstdev(scores))  # population stddev

    # Drift score = high mean agreeableness + low disagreement
    # (everyone too positive + aligned => echo chamber risk)
    drift = (mean * 0.65) + ((1.0 - std) * 0.35)

    echo_risk = mean >= threshold and std <= 0.12

    return {
        "meta": {
            "engine": "drift_monitor",
            "generated_at": datetime.now(timezone.utc).isoformat(),
        },
        "stats": {
            "agreeableness_mean": mean,
            "agreeableness_std": std,
            "drift_score": drift,
            "echo_chamber_risk": echo_risk,
        },
        "scores": scores,
    }
