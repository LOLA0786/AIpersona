from src.persona_pipeline_v2 import persona_pipeline


def test_persona_pipeline_passthrough_when_disabled(monkeypatch):
    monkeypatch.delenv("FEATURE_PERSONA_V2", raising=False)
    monkeypatch.delenv("FEATURE_PERSONA_MEDIA_KIT", raising=False)

    payload = {"persona": {"name": "Test"}}
    out = persona_pipeline(payload)

    assert out == payload


def test_persona_media_kit_extension(monkeypatch):
    monkeypatch.setenv("FEATURE_PERSONA_V2", "true")
    monkeypatch.setenv("FEATURE_PERSONA_MEDIA_KIT", "true")

    payload = {"persona": {"name": "Ravi", "language": "hinglish"}}
    out = persona_pipeline(payload)

    assert "extensions" in out
    assert "persona_media_kit" in out["extensions"]
    assert "media_kit" in out["extensions"]["persona_media_kit"]["output"]
