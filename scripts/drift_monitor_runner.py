#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from datetime import datetime, timezone

from src.monitoring.drift_monitor import detect_drift


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--outdir", default="results")
    p.add_argument("--threshold", type=float, default=0.72)
    args = p.parse_args()

    # Example: later you will load this from real market output json
    agent_outputs = {
        "agent_1": {"text": "Yes, this is perfect. Great idea. Awesome UX."},
        "agent_2": {"text": "Great. Love it. This will work in India."},
        "agent_3": {"text": "Amazing product, nothing to improve."},
        "agent_4": {"text": "Good, good, good. Very nice approach."},
    }

    res = detect_drift(agent_outputs, threshold=args.threshold)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    outfile = outdir / f"drift_{ts}.json"
    outfile.write_text(json.dumps(res, indent=2))

    s = res["stats"]
    print(f"✅ saved: {outfile}")
    print(f"📌 mean={s['agreeableness_mean']:.2f} std={s['agreeableness_std']:.2f} drift={s['drift_score']:.2f} echo_risk={s['echo_chamber_risk']}")


if __name__ == "__main__":
    main()
