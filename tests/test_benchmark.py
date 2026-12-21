import pytest
from lifeos.benchmark import run_benchmark


def test_benchmark_reproducibility_and_split():
    first = run_benchmark(trajectories=4, steps=80, noise_std=0.01, seed=11)
    second = run_benchmark(trajectories=4, steps=80, noise_std=0.01, seed=11)
    assert first == second
    assert set(first["split"]["train_trajectory_ids"]).isdisjoint(
        first["split"]["test_trajectory_ids"]
    )
    assert first["method"]["derivative_estimator"] == "local_polynomial"


def test_gradient_baseline_remains_available():
    report = run_benchmark(trajectories=4, steps=60, derivative_method="gradient")
    assert report["method"]["derivative_estimator"] == "gradient"


def test_rejects_invalid_window():
    with pytest.raises(ValueError):
        run_benchmark(trajectories=4, steps=60, derivative_window=8)
