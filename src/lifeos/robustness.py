"""Repeated-seed robustness and experiment-setting sensitivity utilities."""
from __future__ import annotations

import numpy as np

from lifeos.benchmark import run_benchmark


def run_repeated_benchmarks(*, seeds=(7, 17, 27, 37, 47), **benchmark_kwargs) -> dict:
    """Repeat an identical benchmark across independent RNG seeds.

    Quantiles summarize empirical run-to-run variation; they are not calibrated
    confidence intervals and do not account for model or dataset misspecification.
    """
    seed_values = [int(seed) for seed in seeds]
    if len(seed_values) < 2:
        raise ValueError("at least two seeds are required")
    if len(set(seed_values)) != len(seed_values):
        raise ValueError("seeds must be unique")

    reports = [
        run_benchmark(seed=seed, **benchmark_kwargs)
        for seed in seed_values
    ]
    target_names = [item["target"] for item in reports[0]["metrics"]]
    summary = []
    for target in target_names:
        values = np.asarray([
            next(metric["held_out_vector_field_rmse"] for metric in report["metrics"]
                 if metric["target"] == target)
            for report in reports
        ], dtype=float)
        summary.append({
            "target": target,
            "rmse_mean": float(np.mean(values)),
            "rmse_sample_std": float(np.std(values, ddof=1)),
            "rmse_median": float(np.median(values)),
            "rmse_empirical_q025": float(np.quantile(values, 0.025)),
            "rmse_empirical_q975": float(np.quantile(values, 0.975)),
            "individual_rmse": [float(value) for value in values],
        })
    return {
        "report": "lifeos-repeated-seed-robustness-v0.5",
        "seeds": seed_values,
        "configuration": reports[0]["configuration"],
        "runs": len(reports),
        "metrics": summary,
        "interpretation": (
            "Quantiles and standard deviation describe variation across the listed "
            "seeded runs only; they are not calibrated confidence intervals."
        ),
    }


def run_sensitivity_sweep(*, noise_levels=(0.0, 0.01, 0.02, 0.05),
                          thresholds=(0.01, 0.05, 0.1), seed=7,
                          **benchmark_kwargs) -> dict:
    """Sweep measurement-noise and sparse-fit threshold settings."""
    noises = [float(value) for value in noise_levels]
    cuts = [float(value) for value in thresholds]
    if not noises or any(not np.isfinite(value) or value < 0 for value in noises):
        raise ValueError("noise_levels must be non-empty, finite, and non-negative")
    if not cuts or any(not np.isfinite(value) or value < 0 for value in cuts):
        raise ValueError("thresholds must be non-empty, finite, and non-negative")

    results = []
    for noise in noises:
        for threshold in cuts:
            report = run_benchmark(
                noise_std=noise, threshold=threshold, seed=int(seed), **benchmark_kwargs
            )
            results.append({
                "noise_std": noise,
                "threshold": threshold,
                "metrics": report["metrics"],
                "split": report["split"],
            })
    return {
        "report": "lifeos-noise-threshold-sensitivity-v0.5",
        "seed": int(seed),
        "settings": {"noise_levels": noises, "thresholds": cuts},
        "runs": len(results),
        "results": results,
        "interpretation": (
            "This is a deterministic grid over the declared settings and one seed. "
            "It is a sensitivity map, not a probabilistic uncertainty estimate."
        ),
    }
