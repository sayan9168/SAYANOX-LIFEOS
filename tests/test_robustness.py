import pytest

from lifeos.robustness import run_repeated_benchmarks, run_sensitivity_sweep


BASE = {
    "system": "logistic",
    "trajectories": 4,
    "steps": 60,
    "dt": 0.02,
    "derivative_window": 7,
}


def test_repeated_runs_are_reproducible_and_aggregate_metrics():
    first = run_repeated_benchmarks(seeds=(3, 5), **BASE)
    second = run_repeated_benchmarks(seeds=(3, 5), **BASE)
    assert first == second
    assert first["runs"] == 2
    metric = first["metrics"][0]
    assert metric["target"] == "x1"
    assert len(metric["individual_rmse"]) == 2
    assert metric["rmse_sample_std"] >= 0
    assert metric["rmse_empirical_q025"] <= metric["rmse_empirical_q975"]


def test_repeated_runs_reject_insufficient_or_duplicate_seeds():
    with pytest.raises(ValueError):
        run_repeated_benchmarks(seeds=(1,), **BASE)
    with pytest.raises(ValueError):
        run_repeated_benchmarks(seeds=(1, 1), **BASE)


def test_sensitivity_sweep_grid_size_and_reproducibility():
    first = run_sensitivity_sweep(
        noise_levels=(0.0, 0.02), thresholds=(0.01, 0.05), seed=9, **BASE
    )
    second = run_sensitivity_sweep(
        noise_levels=(0.0, 0.02), thresholds=(0.01, 0.05), seed=9, **BASE
    )
    assert first == second
    assert first["runs"] == 4
    assert len(first["results"]) == 4


def test_sensitivity_sweep_rejects_invalid_values():
    with pytest.raises(ValueError):
        run_sensitivity_sweep(noise_levels=(-0.1,), **BASE)
    with pytest.raises(ValueError):
        run_sensitivity_sweep(thresholds=(), **BASE)
