from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any, List
from datetime import datetime, timezone
import random
import math


@dataclass
class AgentOpinion:
    agent_id: str
    probability: float  # 0..1
    rationale: str


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def _sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def simulate_agent_opinion(agent_id: str, prompt: str, seed: int | None = None) -> AgentOpinion:
    """
    Stubbed agent reasoning.
    Replace later with real LLM calls (Intent Engine / UAAL).
    """
    if seed is not None:
        random.seed(seed + hash(agent_id) % 10_000)

    base = random.uniform(0.15, 0.85)
    rationale = (
        f"[{agent_id}] Opinion based on persona heuristics: "
        f"value sensitivity, trust signals, WhatsApp influence, language tone."
    )
    return AgentOpinion(agent_id=agent_id, probability=base, rationale=rationale)


def delphi_consensus(
    prompt: str,
    agents: List[str],
    rounds: int = 3,
    influence_threshold: float = 0.15,
    temperature: float = 0.35,
    seed: int | None = 42,
) -> Dict[str, Any]:
    """
    Delphi consensus loop:
    - Round 1: independent opinions
    - Round 2+: agents read dissenting rationales (where probability differs > threshold)
      and adjust their probability (not forced to agree).
    """
    history: List[Dict[str, Any]] = []
    opinions: Dict[str, AgentOpinion] = {}

    # Round 1
    for a in agents:
        opinions[a] = simulate_agent_opinion(a, prompt, seed=seed)

    history.append(
        {
            "round": 1,
            "opinions": {k: {"p": v.probability, "rationale": v.rationale} for k, v in opinions.items()},
        }
    )

    # Further rounds
    for r in range(2, rounds + 1):
        new_opinions: Dict[str, AgentOpinion] = {}

        for a in agents:
            my_p = opinions[a].probability

            # find dissenters
            dissenters = []
            for other, op in opinions.items():
                if other == a:
                    continue
                if abs(op.probability - my_p) >= influence_threshold:
                    dissenters.append(op)

            # compute adjustment
            if dissenters:
                avg_dissent = sum(d.probability for d in dissenters) / len(dissenters)
                # move slightly toward dissent average (not full converge)
                delta = (avg_dissent - my_p) * temperature
                adjusted = _clamp(my_p + delta)
                rationale = (
                    f"[{a}] Adjusted from {my_p:.2f} to {adjusted:.2f} "
                    f"after reading {len(dissenters)} dissenting arguments."
                )
                new_opinions[a] = AgentOpinion(agent_id=a, probability=adjusted, rationale=rationale)
            else:
                # no dissenters -> stable
                new_opinions[a] = AgentOpinion(agent_id=a, probability=my_p, rationale=f"[{a}] No dissent found; kept view.")

        opinions = new_opinions
        history.append(
            {
                "round": r,
                "opinions": {k: {"p": v.probability, "rationale": v.rationale} for k, v in opinions.items()},
            }
        )

    probs = [opinions[a].probability for a in agents]
    consensus_p = sum(probs) / len(probs)
    divergence = max(probs) - min(probs)

    return {
        "meta": {
            "engine": "delphi",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "rounds": rounds,
            "influence_threshold": influence_threshold,
            "temperature": temperature,
        },
        "prompt": prompt,
        "agents": agents,
        "history": history,
        "result": {
            "consensus_probability": consensus_p,
            "divergence": divergence,
            "min_p": min(probs),
            "max_p": max(probs),
        },
    }
