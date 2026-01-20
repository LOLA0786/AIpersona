#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from datetime import datetime, timezone

from src.backtesting.engine import run_backtest


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--case", required=True, help="Ground truth case_id, e.g. upi_feature_2024_fail")
    p.add_argument("--mode", default="delphi", choices=["delphi"])
    p.add_argument("--outdir", default="results")
    args = p.parse_args()

    res = run_backtest(case_id=args.case, mode=args.mode)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    outfile = outdir / f"backtest_{args.case}_{ts}.json"
    outfile.write_text(json.dumps(res, indent=2))

    verdict = res["evaluation"]["verdict"]
    pred = res["evaluation"]["predicted_fail_probability"]
    truth = res["evaluation"]["truth_outcome"]

    print(f"✅ saved: {outfile}")
    print(f"📌 verdict={verdict} truth={truth} predicted_fail_p={pred:.2f}")


if __name__ == "__main__":
    main()
