"""Local linear stability analysis for the Lotka-Volterra coexistence equilibrium."""
from __future__ import annotations

import numpy as np


def analyze_lotka_volterra_stability(parameters: dict) -> dict:
    """Return coexistence equilibrium and Jacobian eigenvalue classification.

    For positive rates the ideal Lotka-Volterra coexistence equilibrium is a
    linear center (purely imaginary eigenvalues), not an asymptotically stable
    attractor. Nonlinear closed orbits are not assessed by this local analysis.
    """
    if not isinstance(parameters, dict):
        raise TypeError("parameters must be a mapping")
    required = ("alpha", "beta", "gamma", "delta")
    try:
        rates = {key: float(parameters[key]) for key in required}
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("parameters must contain numeric alpha, beta, gamma, delta") from exc
    if not all(np.isfinite(value) and value > 0 for value in rates.values()):
        raise ValueError("all four rate parameters must be finite and positive")
    alpha, beta, gamma, delta = (rates[key] for key in required)
    prey_eq, predator_eq = gamma / delta, alpha / beta
    jacobian = np.array([[0.0, -beta * prey_eq],
                         [delta * predator_eq, 0.0]])
    eigenvalues = np.linalg.eigvals(jacobian)
    real_parts = eigenvalues.real
    tolerance = 1e-10
    if np.all(real_parts < -tolerance):
        classification = "locally_asymptotically_stable"
    elif np.any(real_parts > tolerance):
        classification = "unstable"
    elif np.all(np.abs(real_parts) <= tolerance):
        classification = "linear_center_neutrally_stable"
    else:
        classification = "nonhyperbolic_requires_further_analysis"
    return {
        "report": "lifeos-lotka-volterra-stability-v1",
        "equilibrium": {"prey": float(prey_eq), "predator": float(predator_eq)},
        "jacobian": jacobian.tolist(),
        "eigenvalues": [{"real": float(value.real), "imag": float(value.imag)} for value in eigenvalues],
        "classification": classification,
        "angular_frequency": float(np.sqrt(alpha * gamma)),
        "parameters": rates,
        "warning": "Local linearization only. The ideal Lotka-Volterra center is not asymptotically stable; this does not establish stability of a real ecosystem.",
    }
