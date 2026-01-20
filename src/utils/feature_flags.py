from __future__ import annotations

import os
from pathlib import Path

try:
    import yaml
except Exception:
    yaml = None


DEFAULTS = {
    "persona_v2": False,
    "multimodal_personas": False,
    "agentic_debate": False,
    "persona_media_kit": False,
    "persona_flywheel_store": False,
}


def _to_bool(x):
    if isinstance(x, bool):
        return x
    if x is None:
        return False
    s = str(x).strip().lower()
    return s in ("1", "true", "yes", "y", "on")


def load_feature_flags(config_path: str = "configs/features.yaml") -> dict:
    """
    Loads feature flags from YAML with safe fallbacks.
    Never breaks runtime if yaml/file missing.
    Env overrides supported (highest priority).
    """
    flags = dict(DEFAULTS)

    p = Path(config_path)
    if yaml is not None and p.exists():
        try:
            data = yaml.safe_load(p.read_text()) or {}
            feats = (data.get("features") or {})
            for k in flags.keys():
                if k in feats:
                    flags[k] = _to_bool(feats[k])
        except Exception:
            # never break because config is malformed
            pass

    env_map = {
        "persona_v2": "FEATURE_PERSONA_V2",
        "multimodal_personas": "FEATURE_MULTIMODAL_PERSONAS",
        "agentic_debate": "FEATURE_AGENTIC_DEBATE",
        "persona_media_kit": "FEATURE_PERSONA_MEDIA_KIT",
        "persona_flywheel_store": "FEATURE_PERSONA_FLYWHEEL_STORE",
    }
    for k, envk in env_map.items():
        if envk in os.environ:
            flags[k] = _to_bool(os.environ.get(envk))

    return flags
