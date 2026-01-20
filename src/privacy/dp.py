from __future__ import annotations

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import math
import random
from datetime import datetime, timezone


def _laplace_noise(scale: float) -> float:
    """
    Laplace noise with mean 0, scale b.
    Using inverse CDF sampling.
    """
    if scale <= 0:
        return 0.0
    u = random.random() - 0.5
    return -scale * math.copysign(1.0, u) * math.log(1 - 2 * abs(u))


def _gaussian_noise(sigma: float) -> float:
    if sigma <= 0:
        return 0.0
    return random.gauss(0.0, sigma)


@dataclass
class DPConfig:
    mechanism: str = "laplace"  # laplace|gaussian
    epsilon: float = 1.0
    delta: float = 1e-5  # used for gaussian
    seed: int = 42


def dp_mean(
    values: List[float],
    *,
    lower: float,
    upper: float,
    cfg: DPConfig,
) -> Dict[str, Any]:
    """
    Differentially private mean for bounded values [lower, upper].
    For Laplace:
        sensitivity = (upper-lower)/n
        noise scale b = sensitivity/epsilon
    """
    if not values:
        return {"dp_mean": None, "n": 0}

    random.seed(cfg.seed)

    n = len(values)
    clipped = [max(lower, min(upper, float(v))) for v in values]
    true_mean = sum(clipped) / n

    sensitivity = (upper - lower) / max(1, n)

    if cfg.mechanism == "laplace":
        b = sensitivity / max(1e-9, cfg.epsilon)
        noisy = true_mean + _laplace_noise(b)
        mech_meta = {"b": b}
    elif cfg.mechanism == "gaussian":
        # simplified gaussian sigma calibration (practical heuristic)
        # sigma ~ sensitivity * sqrt(2 ln(1.25/delta)) / epsilon
        sigma = sensitivity * math.sqrt(2 * math.log(1.25 / max(cfg.delta, 1e-12))) / max(1e-9, cfg.epsilon)
        noisy = true_mean + _gaussian_noise(sigma)
        mech_meta = {"sigma": sigma}
    else:
        raise ValueError(f"Unknown DP mechanism: {cfg.mechanism}")

    noisy = max(lower, min(upper, noisy))

    return {
        "dp_mean": noisy,
        "true_mean": true_mean,
        "n": n,
        "lower": lower,
        "upper": upper,
        "epsilon": cfg.epsilon,
        "delta": cfg.delta,
        "mechanism": cfg.mechanism,
        "mechanism_meta": mech_meta,
    }


def dp_release_summary(
    raw_metrics: Dict[str, List[float]],
    bounds: Dict[str, Dict[str, float]],
    cfg: DPConfig,
) -> Dict[str, Any]:
    """
    raw_metrics: metric -> list of values
    bounds: metric -> {"lower":..., "upper":...}
    """
    out: Dict[str, Any] = {
        "meta": {
            "engine": "dp_layer",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "mechanism": cfg.mechanism,
            "epsilon": cfg.epsilon,
            "delta": cfg.delta,
        },
        "dp_metrics": {},
    }

    for metric, vals in raw_metrics.items():
        if metric not in bounds:
            continue
        lower = float(bounds[metric]["lower"])
        upper = float(bounds[metric]["upper"])
        out["dp_metrics"][metric] = dp_mean(vals, lower=lower, upper=upper, cfg=cfg)

    return out
