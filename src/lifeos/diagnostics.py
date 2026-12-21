"""Blocked cross-validation and residual diagnostics for sparse models."""
from __future__ import annotations

import numpy as np

from lifeos.discovery import polynomial_library, sparse_fit


def _predict_from_fit(data: np.ndarray, fit: dict, degree: int) -> np.ndarray:
    design, names = polynomial_library(data, degree)
    terms = {item["term"]: item["coefficient"] for item in fit["terms"]}
    coefficients = np.asarray([terms.get(name, 0.0) for name in names], dtype=float)
    return design @ coefficients


def blocked_cross_validation(data, target, *, n_splits: int = 5,
                             degree: int = 2, threshold: float = 0.05) -> dict:
    """Evaluate contiguous held-out blocks; this is not forward-time forecasting.

    Each fold holds out one contiguous block and trains on all remaining rows.
    For strongly autocorrelated time series, users should prefer a separate
    forward-chaining evaluation before making forecasting claims.
    """
    x, y = np.asarray(data, dtype=float), np.asarray(target, dtype=float)
    if x.ndim != 2 or y.ndim != 1 or x.shape[0] != y.size:
        raise ValueError("data must be 2D and target 1D with matching rows")
    if y.size < 4 or not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("data must be finite and contain at least four rows")
    if not isinstance(n_splits, int) or not 2 <= n_splits <= y.size:
        raise ValueError("n_splits must be an integer between 2 and the sample count")
    if not 1 <= degree <= 5 or not np.isfinite(threshold) or threshold < 0:
        raise ValueError("degree must be 1..5 and threshold finite and non-negative")

    blocks = np.array_split(np.arange(y.size), n_splits)
    folds, all_residuals = [], np.empty(y.size, dtype=float)
    for fold_index, test_ids in enumerate(blocks):
        train_mask = np.ones(y.size, dtype=bool)
        train_mask[test_ids] = False
        fit = sparse_fit(x[train_mask], y[train_mask], degree=degree, threshold=threshold)
        prediction = _predict_from_fit(x[test_ids], fit, degree)
        residual = y[test_ids] - prediction
        all_residuals[test_ids] = residual
        baseline = float(np.mean(y[train_mask]))
        baseline_rmse = float(np.sqrt(np.mean((y[test_ids] - baseline) ** 2)))
        rmse = float(np.sqrt(np.mean(residual ** 2)))
        total = float(np.sum((y[test_ids] - np.mean(y[test_ids])) ** 2))
        r2 = 1.0 - float(np.sum(residual ** 2)) / total if total > 0 else None
        folds.append({
            "fold": fold_index + 1,
            "test_start": int(test_ids[0]),
            "test_end_exclusive": int(test_ids[-1] + 1),
            "n_train": int(np.sum(train_mask)),
            "n_test": int(test_ids.size),
            "rmse": rmse,
            "baseline_mean_predictor_rmse": baseline_rmse,
            "r2_test": r2,
            "active_terms": int(len(fit["terms"])),
        })
    scores = np.asarray([fold["rmse"] for fold in folds], dtype=float)
    return {
        "report": "lifeos-blocked-cross-validation-v0.7",
        "method": "contiguous blocked K-fold; each held-out block is predicted by a model trained on all other blocks",
        "n_samples": int(y.size),
        "n_splits": n_splits,
        "degree": degree,
        "threshold": float(threshold),
        "aggregate": {
            "rmse_mean": float(np.mean(scores)),
            "rmse_sample_std": float(np.std(scores, ddof=1)) if scores.size > 1 else None,
            "baseline_rmse_mean": float(np.mean([f["baseline_mean_predictor_rmse"] for f in folds])),
        },
        "folds": folds,
        "out_of_fold_residuals": all_residuals.tolist(),
        "limitations": [
            "Blocked K-fold is not forward-chaining forecasting and may train on observations later than a held-out block.",
            "Temporal dependence can make nominal fold errors optimistic; use a predeclared forward-time holdout for forecasting claims.",
            "This evaluates the selected threshold; hyperparameter selection requires nested validation to avoid selection bias.",
        ],
    }


def residual_diagnostics(residuals, *, n_bootstrap: int = 1000, seed: int = 7) -> dict:
    """Summarize residual shape and bootstrap the residual mean only."""
    values = np.asarray(residuals, dtype=float)
    if values.ndim != 1 or values.size < 3 or not np.all(np.isfinite(values)):
        raise ValueError("residuals must be a finite 1D array with at least three values")
    if not isinstance(n_bootstrap, int) or n_bootstrap < 100:
        raise ValueError("n_bootstrap must be an integer >= 100")
    if not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    centered = values - np.mean(values)
    variance = float(np.mean(centered ** 2))
    std = float(np.sqrt(variance))
    lag1 = float(np.corrcoef(values[:-1], values[1:])[0, 1]) if std > 0 else None
    if not np.isfinite(lag1) if lag1 is not None else False:
        lag1 = None
    skewness = float(np.mean(centered ** 3) / std ** 3) if std > 0 else 0.0
    kurtosis = float(np.mean(centered ** 4) / std ** 4 - 3.0) if std > 0 else 0.0
    differences = np.diff(values)
    dw = float(np.sum(differences ** 2) / np.sum(values ** 2)) if np.sum(values ** 2) > 0 else None
    rng = np.random.default_rng(seed)
    indices = rng.integers(0, values.size, size=(n_bootstrap, values.size))
    means = np.mean(values[indices], axis=1)
    low, high = np.quantile(means, [0.025, 0.975])
    return {
        "n_residuals": int(values.size),
        "mean": float(np.mean(values)),
        "std_population": std,
        "median": float(np.median(values)),
        "lag1_autocorrelation_in_observed_order": lag1,
        "skewness_moment": skewness,
        "excess_kurtosis_moment": kurtosis,
        "durbin_watson_descriptive": dw,
        "bootstrap_mean_interval_percentile_95": [float(low), float(high)],
        "bootstrap_resamples": n_bootstrap,
        "seed": seed,
        "warning": "The percentile interval is a residual-resampling summary for the mean, not a prediction interval or proof of independent, Gaussian residuals. Inspect residual plots and dependence structure.",
    }
