import numpy as np
import pytest

from lifeos.bifurcation import estimate_logistic_map_lyapunov, logistic_map_bifurcation


def test_bifurcation_sweep_is_deterministic_and_bounded():
    rates = [2.8, 3.2, 3.9]
    first = logistic_map_bifurcation(rates, iterations=500, transient=300)
    second = logistic_map_bifurcation(rates, iterations=500, transient=300)
    assert first == second
    assert [item["r"] for item in first["points"]] == rates
    assert all(len(item["orbit_samples"]) == 80 for item in first["points"])
    assert np.isfinite([item["lyapunov_exponent"] for item in first["points"]]).all()


def test_logistic_map_lyapunov_at_r4_is_positive_candidate():
    result = estimate_logistic_map_lyapunov(4.0, iterations=5000, transient=1000)
    assert result["lyapunov_exponent"] > 0.4
    assert result["indicator"] == "positive_lyapunov_chaos_candidate"


@pytest.mark.parametrize("rates", [[-0.1], [4.1], [], [float("nan")]])
def test_bifurcation_rejects_invalid_rates(rates):
    with pytest.raises(ValueError):
        logistic_map_bifurcation(rates)


def test_bifurcation_rejects_invalid_iteration_settings():
    with pytest.raises(ValueError):
        logistic_map_bifurcation([3.8], iterations=10)
    with pytest.raises(ValueError):
        logistic_map_bifurcation([3.8], iterations=100, transient=100)
