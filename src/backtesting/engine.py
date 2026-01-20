from __future__ import annotations

from typing import Dict, Any
from pathlib import Path
import json
from datetime import datetime, timezone

from src.agentic.delphi import delphi_consensus


def load_case(case_id: str, base_dir: str = "vaults/ground_truth/cases") -> Dict[str, Any]:
    p = Path(base_dir) / f"{case_id}.json"
    if not p.exists():
        raise FileNotFoundError(f"Ground truth case not found: {p}")
    return json.loads(p.read_text())


def evaluate_prediction(case: Dict[str, Any], predicted_fail_probability: float) -> Dict[str, Any]:
    truth = case["ground_truth"]["outcome"]
    rule = case.get("eval_rule", {})
    expected_min = float(rule.get("expected_fail_probability_min", 0.5))

    verdict = "pass" if predicted_fail_probability >= expected_min and truth == "fail" else "fail"

    return {
        "truth_outcome": truth,
        "expected_fail_probability_min": expected_min,
        "predicted_fail_probability": predicted_fail_probability,
        "verdict": verdict,
    }


def run_backtest(case_id: str, mode: str = "delphi") -> Dict[str, Any]:
    case = load_case(case_id)

    prompt = (
        f"Backtest Case: {case['title']}\n"
        f"Context: {case['description']}\n"
        f"Question: What is the probability this launch fails in India?\n"
        f"Return failure probability in [0..1] with rationale.\n"
    )

    agents = [
        "persona_mumbai_24yo",
        "persona_indore_24yo",
        "persona_delhi_parent_wealthy",
        "persona_chennai_techie",
        "persona_rural_smb_owner",
    ]

    if mode == "delphi":
        result = delphi_consensus(
            prompt=prompt,
            agents=agents,
            rounds=3,
            influence_threshold=0.15,
            temperature=0.35,
        )
        # for this backtest, interpret consensus_probability as "fail prob"
        predicted_fail_p = float(result["result"]["consensus_probability"])
        eval_res = evaluate_prediction(case, predicted_fail_p)

        return {
            "meta": {
                "engine": "backtesting",
                "case_id": case_id,
                "mode": mode,
                "generated_at": datetime.now(timezone.utc).isoformat(),
            },
            "case": case,
            "agentic_result": result,
            "evaluation": eval_res,
        }

    raise ValueError(f"Unsupported mode: {mode}")
