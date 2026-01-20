from __future__ import annotations

from typing import Dict, Any, Optional
from datetime import datetime

from src.extensions.base import Extension, ExtensionResult


class PersonaMediaKitExtension(Extension):
    name = "persona_media_kit"

    def run(self, payload: Dict[str, Any], ctx: Optional[Dict[str, Any]] = None) -> ExtensionResult:
        """
        Plug-play media kit generator.
        Current stage: stub output so product has multimodal fields immediately.
        Later: swap stub with SDXL/voice/TTS provider without touching pipeline.
        """
        persona = payload.get("persona", {})
        persona_name = persona.get("name", "Unknown Persona")
        language = persona.get("language", "hinglish")

        kit = {
            "avatar": {
                "status": "stub",
                "prompt": f"Ultra-realistic avatar of {persona_name}, India context, studio lighting",
                "image_path": None,
            },
            "voice": {
                "status": "stub",
                "language": language,
                "sample_script": f"Hi, I'm {persona_name}. I buy based on trust, value, and WhatsApp recommendations.",
                "audio_path": None,
            },
            "festival_variants": [
                {"festival": "Diwali", "status": "stub"},
                {"festival": "Eid", "status": "stub"},
                {"festival": "Pongal", "status": "stub"},
            ],
        }

        return ExtensionResult(
            name=self.name,
            enabled=True,
            output={"media_kit": kit},
            meta={"generated_at": datetime.utcnow().isoformat() + "Z"},
        )
