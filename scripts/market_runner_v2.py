#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from datetime import datetime

from src.agentic.delphi import delphi_consensus


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", default="delphi", choices=["delphi"])
    p.add_argument("--influence_threshold", type=float, default=0.15)
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--temperature", type=float, default=0.35)
    p.add_argument("--outdir", default="results")
    p.add_argument("--prompt", default="Test: Launch a new UPI credit feature for Tier-2 India?")
    args = p.parse_args()

    agents = [
        "persona_mumbai_24yo",
        "persona_indore_24yo",
        "persona_delhi_parent_wealthy",
        "persona_chennai_techie",
        "persona_rural_smb_owner",
    ]

    if args.mode == "delphi":
        res = delphi_consensus(
            prompt=args.prompt,
            agents=agents,
            rounds=args.rounds,
            influence_threshold=args.influence_threshold,
            temperature=args.temperature,
        )
    else:
        raise SystemExit("Unsupported mode")

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    outfile = outdir / f"market_delphi_{ts}.json"
    outfile.write_text(json.dumps(res, indent=2))

    print(f"✅ saved: {outfile}")


if __name__ == "__main__":
    main()
