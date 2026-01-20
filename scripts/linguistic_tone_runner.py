#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from src.linguistics.tone_engine import persona_copy_feedback


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--region", default="delhi")
    p.add_argument("--slang_weight", type=float, default=0.7)
    p.add_argument("--copy", default="Leverage synergy with our premium solution for seamless payments.")
    args = p.parse_args()

    persona = {
        "region": args.region,
        "local_slang_weight": args.slang_weight,
    }

    res = persona_copy_feedback(args.copy, persona)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
