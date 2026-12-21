"""Bifurcation and Lyapunov diagnostics for the discrete logistic map."""
from __future__ import annotations

import numpy as np


def _validate_parameters(r_values, x0, iterations, transient):
    rates = np.asarray(r_values, dtype=float)
    if rates.ndim != 1 or rates.size == 0 or not np.isfinite(rates).all():
        raise ValueError("r_values must be a non-empty finite one-dimensional sequence")
    if np.any((rates < 0) | (rates > 4)):
        raise ValueError("logistic-map r values must lie in [0, 4]")
    if not np.isfinite(x0) or not 0 < x0 < 1:
        raise ValueError("x0 must be finite and strictly between 0 and 1")
    if not isinstance(iterations, int) or iterations < 20:
        raise ValueError("iterations must be an integer >= 20")
    if not isinstance(transient, int) or transient < 0 or transient >= iterations:
        raise ValueError("transient must be an integer in [0, iterations)")


def logistic_map_bifurcation(r_values, x0: float = 0.213, iterations: int = 1200,
                              transient: int = 800, samples_per_parameter: int = 80) -> dict:
    """Return post-transient orbit samples and Lyapunov estimates across r values."""
    rates = np.asarray(r_values, dtype=float)
    _validate_parameters(rates, x0, iterations, transient)
    if not isinstance(samples_per_parameter, int) or samples_per_parameter < 1:
        raise ValueError("samples_per_parameter must be a positive integer")
    points: list[dict] = []
    exponents: list[float] = []
    for rate in rates:
        x = float(x0)
        orbit: list[float] = []
        logs: list[float] = []
        for index in range(iterations):
            derivative = abs(float(rate) * (1.0 - 2.0 * x))
            if index >= transient:
                logs.append(float(np.log(max(derivative, np.finfo(float).tiny))))
                if len(orbit) < samples_per_parameter:
                    orbit.append(x)
            x = float(rate) * x * (1.0 - x)
        exponent = float(np.mean(logs)) if logs else float("nan")
        exponents.append(exponent)
        points.append({"r": float(rate), "orbit_samples": orbit,
                       "lyapunov_exponent": exponent,
                       "dynamical_indicator": ("positive_lyapunov_chaos_candidate"
                           if exponent > 1e-3 else "non_positive_lyapunov_not_classified_as_chaotic")})
    return {
        "report": "lifeos-logistic-map-bifurcation-v1",
        "map": "x[n+1] = r * x[n] * (1 - x[n])",
        "initial_condition": float(x0),
        "iterations": iterations,
        "transient_discarded": transient,
        "points": points,
        "limitations": [
            "Finite-time Lyapunov estimates are diagnostics, not proof of chaos.",
            "Results depend on initial condition, transient length, finite precision and sampling.",
            "This discrete logistic map is a mathematical benchmark, not a validated model of a real system.",
        ],
    }


def estimate_logistic_map_lyapunov(r: float, x0: float = 0.213,
                                   iterations: int = 5000, transient: int = 1000) -> dict:
    """Estimate the logistic-map largest Lyapunov exponent by orbit averaging."""
    result = logistic_map_bifurcation([r], x0=x0, iterations=iterations,
                                      transient=transient, samples_per_parameter=1)
    point = result["points"][0]
    return {
        "report": "lifeos-logistic-map-lyapunov-v1",
        "r": point["r"],
        "lyapunov_exponent": point["lyapunov_exponent"],
        "indicator": point["dynamical_indicator"],
        "limitations": result["limitations"],
    }
