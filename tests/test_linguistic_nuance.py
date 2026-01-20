from src.linguistics.tone_engine import apply_linguistic_nuance


def test_apply_linguistic_nuance_returns_keys():
    out = apply_linguistic_nuance(
        "This is too corporate.",
        {"region": "delhi", "local_slang_weight": 0.8},
        seed=1
    )
    assert "nuanced" in out
    assert "meta" in out
    assert out["meta"]["region"] == "delhi"
