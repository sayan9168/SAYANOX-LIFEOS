import numpy as np
import pytest

from lifeos.benchmark import run_benchmark
from lifeos.systems import SYSTEMS, simulate_system, vector_field


@pytest.mark.parametrize("system", SYSTEMS)
def test_system_simulation_shape_and_finite_values(system):
    initial = {"lotka_volterra": [8.0, 3.0], "logistic": [3.0],
               "lorenz": [1.0, 1.0, 1.0]}[system]
    time, states = simulate_system(system, np.asarray(initial), steps=30, dt=0.005)
    assert states.shape == (30, len(initial))
    assert np.all(np.isfinite(states))
    assert time[0] == 0.0


@pytest.mark.parametrize("system", SYSTEMS)
def test_benchmark_is_reproducible_and_splits_whole_trajectories(system):
    dt = 0.005 if system == "lorenz" else 0.02
    first = run_benchmark(system=system, trajectories=4, steps=60, dt=dt,
                          noise_std=0.001, seed=13, derivative_window=7)
    second = run_benchmark(system=system, trajectories=4, steps=60, dt=dt,
                           noise_std=0.001, seed=13, derivative_window=7)
    assert first == second
    assert set(first["split"]["train_trajectory_ids"]).isdisjoint(
        first["split"]["test_trajectory_ids"]
    )
    assert len(first["metrics"]) == {"lotka_volterra": 2, "logistic": 1, "lorenz": 3}[system]
    assert len(first["per_test_trajectory"]) == first["split"]["test_trajectories"]


def test_vector_field_rejects_wrong_dimension():
    with pytest.raises(ValueError):
        vector_field("lorenz", np.asarray([1.0, 2.0]))


def test_unknown_system_is_rejected():
    with pytest.raises(ValueError):
        run_benchmark(system="unknown")


def test_gradient_baseline_remains_available():
    report = run_benchmark(system="logistic", trajectories=4, steps=60,
                           derivative_method="gradient")
    assert report["method"]["derivative_estimator"] == "gradient"
