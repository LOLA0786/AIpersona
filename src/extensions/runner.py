from __future__ import annotations

from typing import Dict, Any
from src.utils.feature_flags import load_feature_flags


def run_extensions(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Executes enabled extensions safely.
    Does NOT mutate input payload.
    Returns: {"extensions": {ext_name: {...}}}
    """
    flags = load_feature_flags()
    out: Dict[str, Any] = {"extensions": {}}

    if flags.get("persona_media_kit"):
        try:
            from src.extensions.persona_media_kit import PersonaMediaKitExtension

            ext = PersonaMediaKitExtension()
            res = ext.run(payload)
            out["extensions"][res.name] = {"output": res.output, "meta": res.meta}
        except Exception as e:
            out["extensions"]["persona_media_kit"] = {"error": str(e)}

    return out
