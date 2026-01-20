from src.agentic.delphi import delphi_consensus


def test_delphi_returns_expected_keys():
    res = delphi_consensus(
        prompt="Test prompt",
        agents=["a1", "a2", "a3"],
        rounds=2,
        influence_threshold=0.10,
        temperature=0.5,
        seed=123,
    )

    assert "meta" in res
    assert "history" in res
    assert "result" in res
    assert len(res["history"]) == 2
    assert 0.0 <= res["result"]["consensus_probability"] <= 1.0
