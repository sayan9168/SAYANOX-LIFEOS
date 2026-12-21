import numpy as np
import pytest
from lifeos.simulation import lotka_volterra


def test_reproducible_finite_simulation():
    a, b = lotka_volterra(steps=100), lotka_volterra(steps=100)
    for key in a:
        np.testing.assert_array_equal(a[key], b[key])
        assert np.isfinite(a[key]).all()


@pytest.mark.parametrize("kwargs", [{"steps": 1}, {"dt": 0}, {"prey0": -1}])
def test_invalid_simulation_inputs(kwargs):
    with pytest.raises(ValueError):
        lotka_volterra(**kwargs)
