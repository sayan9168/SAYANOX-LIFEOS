"""Bounded deterministic grid search for synthetic benchmark configurations."""
from __future__ import annotations
from itertools import product
from typing import Any
from lifeos.benchmark import run_benchmark

_ALLOWED = frozenset({"degree", "threshold", "derivative_method", "derivative_window", "noise_std", "train_fraction", "dt"})

def optimize_benchmark(base_config: dict[str, Any], search_space: dict[str, list], *, max_trials: int = 64) -> dict:
    """Search a bounded grid; the reused holdout makes the winning score selection-biased."""
    if not isinstance(base_config, dict) or not isinstance(search_space, dict):
        raise TypeError("base_config and search_space must be objects")
    if not search_space:
        raise ValueError("search_space must not be empty")
    if not 1 <= max_trials <= 4096:
        raise ValueError("max_trials must be between 1 and 4096")
    unknown = set(search_space) - _ALLOWED
    if unknown:
        raise ValueError(f"unsupported search parameters: {', '.join(sorted(unknown))}")
    keys = sorted(search_space)
    choices = []
    total = 1
    for key in keys:
        values = search_space[key]
        if not isinstance(values, list) or not values:
            raise ValueError(f"search_space[{key!r}] must be a non-empty list")
        choices.append(values)
        total *= len(values)
    if total > max_trials:
        raise ValueError(f"grid contains {total} trials, exceeding max_trials={max_trials}")
    trials = []
    for index, combination in enumerate(product(*choices), 1):
        config = dict(base_config)
        config.update(dict(zip(keys, combination, strict=True)))
        result = run_benchmark(**config)
        metrics = result["metrics"]
        score = sum(float(row["held_out_vector_field_rmse"]) for row in metrics) / len(metrics)
        trials.append({"trial": index, "configuration": config, "mean_held_out_vector_field_rmse": score, "per_target_metrics": metrics})
    best = min(trials, key=lambda row: (row["mean_held_out_vector_field_rmse"], tuple((k, repr(v)) for k, v in sorted(row["configuration"].items()))))
    return {"report": "lifeos-benchmark-grid-search-v1", "status": "completed", "objective": "minimize mean held-out vector-field RMSE across targets", "trials_requested": total, "trials_completed": len(trials), "best_trial": best, "trials": trials, "warning": "The benchmark holdout is reused for hyperparameter selection. The winning score is optimistically biased; evaluate the selected configuration on a separate, predeclared untouched test set. Synthetic results do not establish real-world validity."}
