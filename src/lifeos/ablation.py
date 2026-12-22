"""One-factor-at-a-time ablation analysis for benchmark configurations."""
from __future__ import annotations

from typing import Any

from lifeos.benchmark import run_benchmark


def run_benchmark_ablation(
    base_config: dict[str, Any],
    ablations: list[dict[str, Any]],
) -> dict:
    """Compare a baseline with explicit one-factor variants on the same benchmark seed.

    Each ablation item requires a unique name and a non-empty parameter override.
    The benchmark holdout is reused for comparison; this is diagnostic, not
    independent confirmation of a selected configuration.
    """
    if not isinstance(base_config, dict):
        raise TypeError("base_config must be an object")
    if not isinstance(ablations, list) or not ablations:
        raise ValueError("ablations must be a non-empty list")
    baseline = run_benchmark(**base_config)

    def summarize(config: dict[str, Any], result: dict) -> dict:
        metrics = result["metrics"]
        score = sum(float(row["held_out_vector_field_rmse"]) for row in metrics) / len(metrics)
        return {
            "configuration": config,
            "mean_held_out_vector_field_rmse": score,
            "per_target_metrics": metrics,
        }

    baseline_summary = summarize(base_config, baseline)
    names: set[str] = set()
    variants = []
    for item in ablations:
        if not isinstance(item, dict):
            raise TypeError("each ablation must be an object")
        name, overrides = item.get("name"), item.get("overrides")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("each ablation needs a non-empty name")
        if name in names:
            raise ValueError(f"duplicate ablation name: {name}")
        names.add(name)
        if not isinstance(overrides, dict) or not overrides:
            raise ValueError("each ablation needs a non-empty overrides object")
        config = dict(base_config)
        config.update(overrides)
        result = run_benchmark(**config)
        summary = summarize(config, result)
        delta = summary["mean_held_out_vector_field_rmse"] - baseline_summary["mean_held_out_vector_field_rmse"]
        variants.append({
            "name": name,
            "overrides": overrides,
            **summary,
            "rmse_delta_vs_baseline": delta,
            "relative_rmse_change": (
                delta / baseline_summary["mean_held_out_vector_field_rmse"]
                if baseline_summary["mean_held_out_vector_field_rmse"] else None
            ),
        })
    return {
        "report": "lifeos-benchmark-ablation-v1",
        "status": "completed",
        "baseline": baseline_summary,
        "ablations": variants,
        "interpretation": (
            "Positive RMSE delta means worse benchmark error; negative means lower error. "
            "Only listed overrides differ from the baseline configuration."
        ),
        "warning": (
            "This is a one-factor-at-a-time diagnostic on synthetic benchmark data. "
            "The same benchmark holdout is reused across variants, so comparisons are "
            "not independent and do not establish causal feature importance or real-world validity."
        ),
    }
