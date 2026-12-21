import pytest
from lifeos.benchmark import run_benchmark


def test_benchmark_is_reproducible_and_uses_trajectory_holdout():
    first = run_benchmark(trajectories=4, steps=80, seed=19, noise_std=0.01)
    second = run_benchmark(trajectories=4, steps=80, seed=19, noise_std=0.01)
    assert first == second
    assert first["split"]["train_trajectories"] == 3
    assert first["split"]["test_trajectories"] == 1
    assert first["split"]["train_samples"] == 240
    assert first["split"]["test_samples"] == 80
    assert len(first["metrics"]) == 2
    assert all(item["held_out_vector_field_rmse"] >= 0 for item in first["metrics"])


@pytest.mark.parametrize("kwargs", [
    {"trajectories": 2}, {"steps": 4}, {"dt": 0},
    {"noise_std": -0.1}, {"train_fraction": 1.0},
])
def test_benchmark_rejects_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        run_benchmark(**kwargs)
