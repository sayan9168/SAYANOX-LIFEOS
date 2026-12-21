import numpy as np
import pytest
from lifeos.derivatives import local_polynomial_derivative


def test_recovers_quadratic_derivative():
    time = np.linspace(-2.0, 2.0, 41)
    values = time ** 2 + 3 * time + 1
    estimated = local_polynomial_derivative(time, values, window=7, degree=2)
    assert estimated == pytest.approx(2 * time + 3, abs=1e-10)


def test_supports_irregular_time_and_multiple_signals():
    time = np.array([0.0, 0.1, 0.23, 0.4, 0.62, 0.9, 1.2])
    values = np.column_stack((time ** 2, 2 * time ** 2 - time))
    estimated = local_polynomial_derivative(time, values, window=5, degree=2)
    assert estimated[:, 0] == pytest.approx(2 * time, abs=1e-9)
    assert estimated[:, 1] == pytest.approx(4 * time - 1, abs=1e-9)


@pytest.mark.parametrize("window", [2, 4, 20])
def test_rejects_invalid_windows(window):
    with pytest.raises(ValueError):
        local_polynomial_derivative(np.arange(9.0), np.arange(9.0), window=window)
