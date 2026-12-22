import pytest
from lifeos.optimization import optimize_benchmark

def test_grid_search_runs_cartesian_grid():
    result = optimize_benchmark({"system": "logistic", "trajectories": 4, "steps": 30, "seed": 11}, {"degree": [1, 2], "threshold": [0.01, 0.05]})
    assert result["status"] == "completed"
    assert result["trials_requested"] == result["trials_completed"] == 4
    assert result["best_trial"] in result["trials"]
    assert "optimistically biased" in result["warning"]

def test_grid_search_rejects_unknown_and_oversized_grid():
    with pytest.raises(ValueError, match="unsupported"):
        optimize_benchmark({"system": "logistic"}, {"seed": [1]})
    with pytest.raises(ValueError, match="exceeding"):
        optimize_benchmark({"system": "logistic"}, {"degree": [1, 2]}, max_trials=1)

def test_grid_search_rejects_empty_inputs():
    with pytest.raises(ValueError):
        optimize_benchmark({}, {})
    with pytest.raises(ValueError):
        optimize_benchmark({}, {"degree": []})
