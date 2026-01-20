#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from datetime import datetime, timezone

from src.privacy.dp import DPConfig, dp_release_summary
from src.privacy.extractors import extract_metrics_from_delphi


DEFAULT_BOUNDS = {
    "agent_probability": {"lower": 0.0, "upper": 1.0},
    "consensus_probability": {"lower": 0.0, "upper": 1.0},
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="infile", required=True, help="Input market json (delphi output)")
    p.add_argument("--epsilon", type=float, default=1.0)
    p.add_argument("--delta", type=float, default=1e-5)
    p.add_argument("--mechanism", default="laplace", choices=["laplace", "gaussian"])
    p.add_argument("--outdir", default="results")
    args = p.parse_args()

    infile = Path(args.infile)
    raw = json.loads(infile.read_text())

    # extract metrics based on engine type
    engine = raw.get("meta", {}).get("engine") or raw.get("meta", {}).get("mode")
    if (raw.get("meta", {}).get("engine") == "delphi") or ("history" in raw and "result" in raw):
        raw_metrics = extract_metrics_from_delphi(raw)
    else:
        raise SystemExit("Unsupported input schema for DP extraction (only delphi supported for now).")

    cfg = DPConfig(
        mechanism=args.mechanism,
        epsilon=args.epsilon,
        delta=args.delta,
        seed=42,
    )

    dp_out = dp_release_summary(raw_metrics=raw_metrics, bounds=DEFAULT_BOUNDS, cfg=cfg)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    outfile = outdir / f"dp_release_{infile.stem}_{ts}.json"
    outfile.write_text(json.dumps(dp_out, indent=2))

    print(f"✅ saved: {outfile}")
    print("📌 DP summary metrics:", list(dp_out["dp_metrics"].keys()))


if __name__ == "__main__":
    main()
