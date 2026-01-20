from src.backtesting.engine import run_backtest


def test_backtest_structure():
    res = run_backtest("upi_feature_2024_fail", mode="delphi")

    assert "case" in res
    assert "evaluation" in res
    assert res["case"]["case_id"] == "upi_feature_2024_fail"
    assert 0.0 <= res["evaluation"]["predicted_fail_probability"] <= 1.0
