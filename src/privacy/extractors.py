from __future__ import annotations

from typing import Dict, Any, List


def extract_metrics_from_delphi(result: Dict[str, Any]) -> Dict[str, List[float]]:
    """
    Extract shareable metrics from Delphi output.
    For now:
    - per-round probabilities
    - final consensus_probability
    """
    metrics: Dict[str, List[float]] = {
        "agent_probability": [],
        "consensus_probability": [],
    }

    # consensus
    try:
        metrics["consensus_probability"].append(float(result["result"]["consensus_probability"]))
    except Exception:
        pass

    # last round agent probs
    try:
        history = result.get("history", [])
        if history:
            last = history[-1]["opinions"]
            for _, ov in last.items():
                metrics["agent_probability"].append(float(ov["p"]))
    except Exception:
        pass

    return metrics
