from __future__ import annotations

from typing import Dict, Any
from src.utils.feature_flags import load_feature_flags
from src.extensions.runner import run_extensions


def persona_pipeline(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Safe wrapper:
    - If persona_v2 is OFF: returns input unchanged (zero behavior change)
    - If ON: enriches output with enabled extensions
    """
    flags = load_feature_flags()
    if not flags.get("persona_v2"):
        return payload

    enriched = dict(payload)
    enriched.update(run_extensions(payload))
    return enriched
