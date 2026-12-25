import json

from src.backtesting.engine import run_backtest


def test_backtest_structure(tmp_path, monkeypatch):
    # This exercises the engine contract. It supplies no historical evidence.
    monkeypatch.chdir(tmp_path)
    cases = tmp_path / "vaults/ground_truth/cases"
    cases.mkdir(parents=True)
    case = {
        "case_id": "synthetic_failure",
        "title": "Test checkout",
        "description": "Synthetic example for tests only.",
        "ground_truth": {"outcome": "fail"},
        "eval_rule": {"expected_fail_probability_min": 0.5},
    }
    (cases / "synthetic_failure.json").write_text(json.dumps(case), encoding="utf-8")
    res = run_backtest(case["case_id"], mode="delphi")

    assert res["case"] == case
    probability = res["evaluation"]["predicted_fail_probability"]
    assert 0.0 <= probability <= 1.0
    assert res["evaluation"]["verdict"] == ("pass" if probability >= 0.5 else "fail")
