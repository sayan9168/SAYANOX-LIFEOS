import numpy as np
import pytest
from lifeos.uncertainty import split_conformal_interval

def test_conformal_interval_uses_finite_sample_rank():
    result = split_conformal_interval([10.0, 20.0], [-1.0, 2.0, -3.0, 4.0], alpha=0.25)
    assert result["quantile_rank_one_based"] == 4
    assert result["absolute_residual_quantile"] == 4.0
    assert result["intervals"][0] == {"prediction": 10.0, "lower": 6.0, "upper": 14.0}

def test_conformal_interval_is_symmetric_and_deterministic():
    result = split_conformal_interval([0.0], [-2.0, 1.0, 3.0], alpha=0.5)
    assert result["intervals"][0]["lower"] == -result["intervals"][0]["upper"]

@pytest.mark.parametrize("alpha", [0, 1, -0.1, float("nan")])
def test_conformal_interval_rejects_invalid_alpha(alpha):
    with pytest.raises(ValueError):
        split_conformal_interval([1.0], [0.1, 0.2], alpha=alpha)

def test_conformal_interval_rejects_empty_residuals():
    with pytest.raises(ValueError):
        split_conformal_interval([1.0], [])
