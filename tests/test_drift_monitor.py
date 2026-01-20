from src.monitoring.drift_monitor import detect_drift


def test_drift_monitor_outputs_keys():
    agent_outputs = {
        "a1": {"text": "Yes perfect awesome"},
        "a2": {"text": "Great love it"},
        "a3": {"text": "Amazing nothing wrong"},
    }

    res = detect_drift(agent_outputs)
    assert "stats" in res
    assert "agreeableness_mean" in res["stats"]
    assert 0.0 <= res["stats"]["agreeableness_mean"] <= 1.0
