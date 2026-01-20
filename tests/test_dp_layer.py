from src.privacy.dp import DPConfig, dp_mean


def test_dp_mean_bounds():
    cfg = DPConfig(mechanism="laplace", epsilon=1.0, seed=1)
    out = dp_mean([0.2, 0.5, 0.9], lower=0.0, upper=1.0, cfg=cfg)

    assert out["n"] == 3
    assert 0.0 <= out["dp_mean"] <= 1.0
    assert 0.0 <= out["true_mean"] <= 1.0
