#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from src.vision.ui_vision import persona_vision_feedback


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--image", required=True, help="Path to UI screenshot (png/jpg)")
    p.add_argument("--region", default="tier2")
    p.add_argument("--slang_weight", type=float, default=0.7)
    args = p.parse_args()

    persona = {
        "region": args.region,
        "local_slang_weight": args.slang_weight,
    }

    res = persona_vision_feedback(args.image, persona)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
