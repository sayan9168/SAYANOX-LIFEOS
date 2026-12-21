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


def polynomial_library(data: np.ndarray, degree: int = 2):
    """Return polynomial design matrix and human-readable feature names."""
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
    return np.column_stack(columns), names


def sparse_fit(data: np.ndarray, target: np.ndarray, degree: int = 2,
               threshold: float = 0.05, iterations: int = 10) -> dict:
    """Fit sparse polynomial coefficients by sequential thresholded least squares."""
    x, y = np.asarray(data, dtype=float), np.asarray(target, dtype=float)
    if x.ndim != 2 or y.ndim != 1 or x.shape[0] != y.size or not y.size:
        raise ValueError("data must be 2D and target 1D with matching nonzero rows")
    if not np.all(np.isfinite(y)) or threshold < 0 or iterations < 1:
        raise ValueError("target must be finite; threshold non-negative; iterations positive")
    design, names = polynomial_library(x, degree)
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
            "warning": "Exploratory in-sample regression; validate on held-out data. Not causal."}
