import pytest

from lifeos.ablation import run_benchmark_ablation


def test_ablation_reports_baseline_and_variant_deltas():
    report = run_benchmark_ablation(
        {"system": "logistic", "trajectories": 4, "steps": 30, "seed": 9},
        [{"name": "degree-one", "overrides": {"degree": 1}}],
    )
    assert report["status"] == "completed"
    assert len(report["ablations"]) == 1
    variant = report["ablations"][0]
    assert variant["name"] == "degree-one"
    assert isinstance(variant["rmse_delta_vs_baseline"], float)
    assert "same benchmark holdout" in report["warning"]


def test_ablation_rejects_invalid_specs():
    with pytest.raises(ValueError):
        run_benchmark_ablation({}, [])
    with pytest.raises(ValueError):
        run_benchmark_ablation(
            {"system": "logistic", "trajectories": 4, "steps": 30},
            [{"name": "x", "overrides": {}}],
        )
    with pytest.raises(ValueError, match="duplicate"):
        run_benchmark_ablation(
            {"system": "logistic", "trajectories": 4, "steps": 30},
            [
                {"name": "same", "overrides": {"degree": 1}},
                {"name": "same", "overrides": {"degree": 2}},
            ],
        )
