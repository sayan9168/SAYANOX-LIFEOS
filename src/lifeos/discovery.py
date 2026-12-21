"""Exploratory sparse polynomial regression; not a causal discovery method."""
from __future__ import annotations
import numpy as np


def _compositions(total: int, dimensions: int):
    if dimensions == 1:
        yield (total,)
    else:
        for first in range(total, -1, -1):
            for rest in _compositions(total-first, dimensions-1):
                yield (first,) + rest


def polynomial_library(data: np.ndarray, degree: int = 2, *, feature_functions=None):
    """Return polynomial features, optionally followed by validated custom functions.

    ``feature_functions`` maps safe user-chosen labels to callables accepting the full
    2D input matrix and returning one finite value per row. Functions must be pure.
    """
    x = np.asarray(data, dtype=float)
    if x.ndim != 2 or not x.shape[0] or not x.shape[1] or not np.all(np.isfinite(x)):
        raise ValueError("data must be a finite, non-empty 2D array")
    if not 1 <= degree <= 5:
        raise ValueError("degree must be between 1 and 5")
    columns, names = [np.ones(x.shape[0])], ["1"]
    for total in range(1, degree+1):
        for powers in _compositions(total, x.shape[1]):
            term = np.ones(x.shape[0])
            labels = []
            for j, power in enumerate(powers):
                if power:
                    term *= x[:, j]**power
                    labels.append(f"x{j+1}" if power == 1 else f"x{j+1}^{power}")
            columns.append(term)
            names.append("*".join(labels))
    if feature_functions is not None:
        if not isinstance(feature_functions, dict):
            raise TypeError("feature_functions must be a mapping of names to callables")
        for name, function in feature_functions.items():
            if not isinstance(name, str) or not name or name in names or not callable(function):
                raise ValueError("custom feature names must be unique non-empty strings with callables")
            values = np.asarray(function(x), dtype=float)
            if values.shape != (x.shape[0],) or not np.isfinite(values).all():
                raise ValueError(f"custom feature {name!r} must return one finite value per row")
            columns.append(values)
            names.append(name)
    return np.column_stack(columns), names


def sparse_fit(data: np.ndarray, target: np.ndarray, degree: int = 2,
               threshold: float = 0.05, iterations: int = 10, *, feature_functions=None) -> dict:
    """Fit sparse polynomial coefficients by sequential thresholded least squares."""
    x, y = np.asarray(data, dtype=float), np.asarray(target, dtype=float)
    if x.ndim != 2 or y.ndim != 1 or x.shape[0] != y.size or not y.size:
        raise ValueError("data must be 2D and target 1D with matching nonzero rows")
    if (not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)) or not np.isfinite(threshold)
            or threshold < 0 or iterations < 1):
        raise ValueError("data/target must be finite; threshold non-negative; iterations positive")
    design, names = polynomial_library(x, degree, feature_functions=feature_functions)
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    for _ in range(iterations):
        active = np.abs(coef) >= threshold
        if not np.any(active):
            coef[:] = 0
            break
        updated = np.zeros_like(coef)
        updated[active], *_ = np.linalg.lstsq(design[:, active], y, rcond=None)
        if np.array_equal(updated, coef):
            break
        coef = updated
    prediction = design @ coef
    residual = y-prediction
    variance = float(np.sum((y-y.mean())**2))
    r2 = 1.0-float(np.sum(residual**2))/variance if variance else 0.0
    return {"terms": [{"term": n, "coefficient": float(c)}
                      for n, c in zip(names, coef) if c != 0.0],
            "r2_in_sample": r2, "n_samples": int(y.size), "degree": degree,
            "threshold": threshold,
            "conditioning": {"design_condition_number": float(np.linalg.cond(design)),
                             "design_rank": int(np.linalg.matrix_rank(design)),
                             "design_columns": int(design.shape[1]),
                             "warning": "Large condition number indicates numerical instability; inspect feature scaling and collinearity."},
            "warning": "Exploratory in-sample regression; validate on held-out data. Not causal."}
