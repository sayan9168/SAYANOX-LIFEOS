"""Model comparison and equation-support validation utilities."""
from __future__ import annotations
import numpy as np
from lifeos.discovery import polynomial_library, sparse_fit


def compare_sparse_models(data, target, *, thresholds=(0.001, 0.01, 0.05, 0.1), degree=2):
    """Compare sparse fits with AIC/BIC on the supplied fitting data."""
    x, y = np.asarray(data, dtype=float), np.asarray(target, dtype=float)
    cuts = [float(v) for v in thresholds]
    if x.ndim != 2 or y.ndim != 1 or x.shape[0] != y.size or y.size < 2:
        raise ValueError("data must be 2D and target 1D with at least two matching rows")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("data and target must be finite")
    if not cuts or any(not np.isfinite(v) or v < 0 for v in cuts):
        raise ValueError("thresholds must be non-empty, finite, and non-negative")
    design, names = polynomial_library(x, degree)
    candidates = []
    for cut in cuts:
        fit = sparse_fit(x, y, degree=degree, threshold=cut)
        terms = {item["term"]: item["coefficient"] for item in fit["terms"]}
        coef = np.asarray([terms.get(name, 0.0) for name in names])
        residual = y - design @ coef
        rss, n, k = float(residual @ residual), int(y.size), len(fit["terms"])
        likelihood = n * np.log(max(rss / n, np.finfo(float).tiny))
        candidates.append({"threshold": cut, "active_terms": k, "terms": fit["terms"],
            "rmse_in_sample": float(np.sqrt(rss / n)), "r2_in_sample": fit["r2_in_sample"],
            "aic": float(likelihood + 2*k), "bic": float(likelihood + k*np.log(n))})
    best = min(candidates, key=lambda item: (item["bic"], item["aic"]))
    return {"report": "lifeos-sparse-model-comparison-v0.6", "n_samples": int(y.size),
        "degree": degree, "selection_criterion": "minimum BIC; AIC tie-breaker",
        "selected_threshold": best["threshold"], "candidates": candidates,
        "warning": "AIC/BIC use supplied fitting data; use independent holdout or nested validation for predictive assessment."}


def equation_recovery_metrics(true_coefficients, discovered_terms, support_tolerance=1e-8):
    """Score discovered equation support when ground truth is independently known."""
    if not np.isfinite(support_tolerance) or support_tolerance < 0:
        raise ValueError("support_tolerance must be finite and non-negative")
    truth = {str(k): float(v) for k, v in true_coefficients.items()}
    found = {str(item["term"]): float(item["coefficient"]) for item in discovered_terms}
    if any(not np.isfinite(v) for v in list(truth.values()) + list(found.values())):
        raise ValueError("coefficients must be finite")
    ts = {k for k,v in truth.items() if abs(v) > support_tolerance}
    fs = {k for k,v in found.items() if abs(v) > support_tolerance}
    tp, fp, fn = len(ts & fs), len(fs-ts), len(ts-fs)
    precision = tp/(tp+fp) if fs else (1.0 if not ts else 0.0)
    recall = tp/(tp+fn) if ts else 1.0
    f1 = 2*precision*recall/(precision+recall) if precision+recall else 0.0
    union = sorted(ts | fs)
    errors = [found.get(k,0.0)-truth.get(k,0.0) for k in union]
    rmse = float(np.sqrt(np.mean(np.square(errors)))) if errors else 0.0
    return {"true_terms":len(ts),"discovered_terms":len(fs),"true_positive":tp,
        "false_positive":fp,"false_negative":fn,"support_precision":float(precision),
        "support_recall":float(recall),"support_f1":float(f1),
        "coefficient_rmse_over_union_support":rmse,"support_tolerance":float(support_tolerance),
        "warning":"Use only when the ground-truth equation is independently known."}
