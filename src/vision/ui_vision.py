from __future__ import annotations

from typing import Dict, Any
from pathlib import Path
from datetime import datetime, timezone

try:
    from PIL import Image
except Exception:
    Image = None

from src.linguistics.tone_engine import apply_linguistic_nuance


def _basic_image_stats(image_path: str) -> Dict[str, Any]:
    if Image is None:
        return {"error": "PIL not installed (pip install pillow)"}

    p = Path(image_path)
    if not p.exists():
        return {"error": f"Image not found: {image_path}"}

    img = Image.open(p).convert("RGB")
    w, h = img.size

    # compute brightness (0..255)
    pixels = list(img.getdata())
    brightness = sum((r + g + b) / 3 for r, g, b in pixels) / max(1, len(pixels))

    # simple sharpness proxy via edge intensity
    # (very lightweight approximation)
    small = img.resize((max(16, w // 20), max(16, h // 20)))
    sp = list(small.getdata())
    diffs = []
    for i in range(1, len(sp)):
        r1, g1, b1 = sp[i - 1]
        r2, g2, b2 = sp[i]
        diffs.append(abs(r2 - r1) + abs(g2 - g1) + abs(b2 - b1))
    sharpness_proxy = sum(diffs) / max(1, len(diffs))

    return {
        "width": w,
        "height": h,
        "brightness_avg": brightness,
        "sharpness_proxy": sharpness_proxy,
    }


def predict_ui_friction(stats: Dict[str, Any]) -> Dict[str, Any]:
    """
    Heuristic friction predictor (works without Vision LLM).
    Output:
      - friction_score 0..1
      - issues list
    """
    issues = []
    friction = 0.2

    if "error" in stats:
        return {"friction_score": 0.6, "issues": [stats["error"]]}

    w = stats["width"]
    h = stats["height"]
    brightness = stats["brightness_avg"]
    sharp = stats["sharpness_proxy"]

    # low resolution -> hard to read
    if w < 720 or h < 720:
        issues.append("UI screenshot is low resolution; text may be hard to read.")
        friction += 0.2

    # too dark / too bright
    if brightness < 70:
        issues.append("Screen looks too dark; low contrast could increase friction.")
        friction += 0.15
    if brightness > 210:
        issues.append("Screen looks too bright/washed out; users may miss key labels.")
        friction += 0.10

    # very low sharpness proxy -> blurry
    if sharp < 20:
        issues.append("UI appears blurry; potential readability problems.")
        friction += 0.2

    friction = max(0.0, min(1.0, friction))
    return {"friction_score": friction, "issues": issues}


def persona_vision_feedback(image_path: str, persona: Dict[str, Any]) -> Dict[str, Any]:
    """
    Multimodal feedback:
    - read image stats
    - compute friction issues
    - respond in persona linguistic nuance style
    """
    stats = _basic_image_stats(image_path)
    friction = predict_ui_friction(stats)

    if friction["friction_score"] >= 0.75:
        base = "This UI feels confusing. I may drop off during onboarding."
    elif friction["friction_score"] >= 0.50:
        base = "This UI is okay but feels slightly confusing. Needs simplification."
    else:
        base = "This UI looks simple enough. I can complete the flow."

    nuanced = apply_linguistic_nuance(base, persona)

    return {
        "meta": {
            "engine": "vision_feedback",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "image_path": image_path,
        },
        "persona": persona,
        "vision_stats": stats,
        "friction": friction,
        "persona_response": nuanced,
    }
