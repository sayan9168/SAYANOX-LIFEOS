import numpy as np
import pytest
from lifeos.numerical import compare_ode_solvers, integrate_ode

def test_rk4_more_accurate_than_euler_for_exponential_decay():
    rhs = lambda _t, y: -y
    exact = np.exp(-1.0)
    euler = integrate_ode(rhs, [1.0], (0.0, 1.0), 0.05, "euler")
    rk4 = integrate_ode(rhs, [1.0], (0.0, 1.0), 0.05, "rk4")
    assert abs(rk4["state"][-1, 0] - exact) < abs(euler["state"][-1, 0] - exact)
    assert rk4["final_time"] == 1.0

def test_solver_hits_endpoint_with_shortened_final_step():
    result = integrate_ode(lambda _t, y: np.ones_like(y), [0.0], (0.0, 1.0), 0.3)
    assert result["time"][-1] == 1.0
    assert result["state"][-1, 0] == pytest.approx(1.0)

def test_solver_comparison_reports_metrics():
    result = compare_ode_solvers(lambda _t, y: -y, [1.0], (0.0, 1.0), 0.1)
    assert result["report"] == "lifeos-ode-solver-comparison-v1"
    assert result["trajectory_rmse"] > 0

@pytest.mark.parametrize("method", ["adaptive", "bad"])
def test_solver_rejects_unsupported_method(method):
    with pytest.raises(ValueError):
        integrate_ode(lambda _t, y: y, [1.0], (0.0, 1.0), 0.1, method)

def test_solver_rejects_invalid_rhs():
    with pytest.raises(FloatingPointError):
        integrate_ode(lambda _t, _y: [1.0, 2.0], [1.0], (0.0, 1.0), 0.1)
    with pytest.raises(FloatingPointError):
        integrate_ode(lambda _t, _y: [np.nan], [1.0], (0.0, 1.0), 0.1)

def test_solver_rejects_invalid_inputs():
    with pytest.raises(ValueError):
        integrate_ode(lambda _t, y: y, [1.0], (1.0, 1.0), 0.1)
    with pytest.raises(ValueError):
        integrate_ode(lambda _t, y: y, [1.0], (0.0, 1.0), 0.0)
