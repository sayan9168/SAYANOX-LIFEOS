import numpy as np
import pytest

from lifeos.parameters import estimate_lotka_volterra_parameters
from lifeos.simulation import lotka_volterra


def test_parameter_estimator_returns_diagnostics_for_synthetic_data():
    data = lotka_volterra(steps=1200, dt=0.005)
    state = np.column_stack((data["prey"], data["predator"]))
    result = estimate_lotka_volterra_parameters(state, data["time"])
    assert result["report"] == "lifeos-lotka-volterra-parameter-estimation-v1"
    assert set(result["parameters"]) == {"alpha", "beta", "gamma", "delta"}
    assert result["n_samples"] == 1200
    assert result["prey_equation_diagnostics"]["design_rank"] == 2
    assert np.isfinite(list(result["parameters"].values())).all()


def test_parameter_estimator_rejects_invalid_inputs():
    with pytest.raises(ValueError):
        estimate_lotka_volterra_parameters([[1, 2], [2, 3]], [0, 1])
    with pytest.raises(ValueError):
        estimate_lotka_volterra_parameters([[1, 2]] * 5, [0, 1, 2, 3, 3])
    with pytest.raises(ValueError):
        estimate_lotka_volterra_parameters([[1, 2], [2, 3], [3, 4], [4, 5], [5, 6]], [0, 1, 2, 3, 4])
