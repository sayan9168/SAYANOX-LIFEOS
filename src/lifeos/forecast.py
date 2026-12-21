"""Forward-chaining validation for ordered observations."""
from __future__ import annotations
import numpy as np
from lifeos.discovery import polynomial_library, sparse_fit

def forward_chaining_validation(data, target, *, n_splits=5, degree=2, threshold=0.05):
    """Fit only on earlier rows and evaluate on each subsequent contiguous block."""
    x, y = np.asarray(data, dtype=float), np.asarray(target, dtype=float)
    if x.ndim != 2 or y.ndim != 1 or x.shape[0] != y.size:
        raise ValueError("data must be 2D and target 1D with matching rows")
    if y.size < 6 or not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("data must be finite and contain at least six rows")
    if not isinstance(n_splits, int) or not 2 <= n_splits <= y.size - 2:
        raise ValueError("n_splits must be an integer between 2 and sample_count - 2")
    if not isinstance(degree, int) or not 1 <= degree <= 5:
        raise ValueError("degree must be an integer from 1 to 5")
    if not np.isfinite(threshold) or threshold < 0:
        raise ValueError("threshold must be finite and non-negative")
    initial_size = max(3, y.size // (n_splits + 1))
    if n_splits > y.size - initial_size:
        raise ValueError("n_splits creates empty test blocks; reduce folds or add observations")
    blocks = np.array_split(np.arange(initial_size, y.size), n_splits)
    folds, residuals = [], []
    for index, test_ids in enumerate(blocks):
        train_end = int(test_ids[0])
        train_ids = np.arange(train_end)
        fitted = sparse_fit(x[train_ids], y[train_ids], degree=degree, threshold=threshold)
        design, names = polynomial_library(x[test_ids], degree)
        terms = {item["term"]: item["coefficient"] for item in fitted["terms"]}
        coefficients = np.asarray([terms.get(name, 0.0) for name in names])
        prediction = design @ coefficients
        error = y[test_ids] - prediction
        baseline = float(np.mean(y[train_ids]))
        rmse = float(np.sqrt(np.mean(error ** 2)))
        baseline_rmse = float(np.sqrt(np.mean((y[test_ids] - baseline) ** 2)))
        total = float(np.sum((y[test_ids] - np.mean(y[test_ids])) ** 2))
        r2 = 1.0 - float(np.sum(error ** 2)) / total if total > 0 else None
        folds.append({"fold": index + 1, "train_start": 0, "train_end_exclusive": train_end,
            "test_start": int(test_ids[0]), "test_end_exclusive": int(test_ids[-1] + 1),
            "n_train": int(train_ids.size), "n_test": int(test_ids.size), "rmse": rmse,
            "baseline_mean_predictor_rmse": baseline_rmse, "r2_test": r2,
            "active_terms": len(fitted["terms"])})
        residuals.extend(error.tolist())
    scores = np.asarray([fold["rmse"] for fold in folds])
    return {"report": "lifeos-forward-chaining-validation-v1.0",
        "method": "expanding-window forward chaining; training rows strictly precede test rows",
        "n_samples": int(y.size), "initial_training_rows": initial_size, "n_splits": n_splits,
        "degree": degree, "threshold": float(threshold),
        "aggregate": {"rmse_mean": float(np.mean(scores)),
            "rmse_sample_std": float(np.std(scores, ddof=1)),
            "baseline_rmse_mean": float(np.mean([f["baseline_mean_predictor_rmse"] for f in folds]))},
        "folds": folds, "out_of_fold_residuals": residuals,
        "limitations": ["Forward chaining does not remove temporal dependence or distribution shift.",
            "Hyperparameter selection still requires nested validation or an untouched test period.",
            "Feature choices must be specified without looking at future test outcomes."]}
