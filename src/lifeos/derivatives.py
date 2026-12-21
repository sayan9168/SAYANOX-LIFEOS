"""Noise-aware local-polynomial derivative estimation using NumPy only."""
from __future__ import annotations
import numpy as np


def local_polynomial_derivative(time: np.ndarray, values: np.ndarray, window: int = 9,
                                degree: int = 2) -> np.ndarray:
    """Estimate derivatives with moving local least-squares polynomial fits."""
    t = np.asarray(time, dtype=float)
    y = np.asarray(values, dtype=float)
    if t.ndim != 1 or t.size < 3 or not np.all(np.isfinite(t)):
        raise ValueError("time must be a finite 1D array with at least 3 points")
    if np.any(np.diff(t) <= 0):
        raise ValueError("time must be strictly increasing")
    if y.ndim == 1:
        y = y[:, None]
        squeeze = True
    elif y.ndim == 2:
        squeeze = False
    else:
        raise ValueError("values must be a 1D or 2D array")
    if y.shape[0] != t.size or not np.all(np.isfinite(y)):
        raise ValueError("values must be finite and match time length")
    if not isinstance(window, (int, np.integer)) or window % 2 != 1 or window > t.size:
        raise ValueError("window must be odd and no larger than the data length")
    if not isinstance(degree, (int, np.integer)) or degree < 1 or degree >= window:
        raise ValueError("degree must be in [1, window)")
    if window < degree + 2:
        raise ValueError("window must contain at least degree + 2 samples")
    half = window // 2
    result = np.empty_like(y, dtype=float)
    for center in range(t.size):
        start = min(max(center - half, 0), t.size - window)
        local_t = t[start:start + window] - t[center]
        scale = float(np.max(np.abs(local_t)))
        if scale <= 0:
            raise ValueError("time window has zero width")
        design = np.vander(local_t / scale, N=degree + 1, increasing=True)
        coefficients, *_ = np.linalg.lstsq(design, y[start:start + window], rcond=None)
        result[center] = coefficients[1] / scale
    return result[:, 0] if squeeze else result
