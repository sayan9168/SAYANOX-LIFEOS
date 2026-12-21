"""Distribution-free split-conformal intervals from calibration residuals."""
from __future__ import annotations
import math
import numpy as np

def split_conformal_interval(predictions, calibration_residuals, *, alpha: float = 0.1) -> dict:
    """Return symmetric intervals using the finite-sample absolute-residual quantile.

    The usual marginal coverage guarantee requires exchangeability between calibration
    examples and future examples; serially dependent time-series residuals may violate it.
    """
    point = np.asarray(predictions, dtype=float)
    residuals = np.asarray(calibration_residuals, dtype=float)
    if point.ndim != 1 or point.size == 0 or not np.all(np.isfinite(point)):
        raise ValueError("predictions must be a non-empty finite 1D sequence")
    if residuals.ndim != 1 or residuals.size == 0 or not np.all(np.isfinite(residuals)):
        raise ValueError("calibration_residuals must be a non-empty finite 1D sequence")
    if not np.isfinite(alpha) or not 0 < alpha < 1:
        raise ValueError("alpha must be strictly between 0 and 1")
    absolute = np.sort(np.abs(residuals))
    rank = min(absolute.size, math.ceil((absolute.size + 1) * (1.0 - alpha)))
    quantile = float(absolute[rank - 1])
    lower, upper = point - quantile, point + quantile
    return {
        "report": "lifeos-split-conformal-interval-v1.0",
        "method": "symmetric absolute-residual split conformal",
        "alpha": float(alpha),
        "nominal_coverage": float(1.0 - alpha),
        "calibration_count": int(absolute.size),
        "quantile_rank_one_based": int(rank),
        "absolute_residual_quantile": quantile,
        "intervals": [
            {"prediction": float(value), "lower": float(lo), "upper": float(hi)}
            for value, lo, hi in zip(point, lower, upper)
        ],
        "limitations": [
            "Nominal marginal coverage assumes exchangeability of calibration and future errors.",
            "Serial dependence and distribution shift can invalidate the coverage assumption.",
            "Calibration residuals must come from data not used to fit the final predictor.",
            "Intervals are not guaranteed time-series prediction bounds.",
        ],
    }
