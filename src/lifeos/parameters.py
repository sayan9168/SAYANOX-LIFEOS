"""Parameter estimation for known low-dimensional dynamical-system models."""
from __future__ import annotations

import numpy as np


def estimate_lotka_volterra_parameters(state, time) -> dict:
    """Estimate alpha, beta, gamma and delta from an observed predator-prey trajectory.

    Uses finite-difference derivatives and two linear least-squares systems:
    dx/dt = alpha*x - beta*x*y; dy/dt = delta*x*y - gamma*y.
    This is an exploratory estimator; derivative noise and model misspecification
    can strongly bias estimates.
    """
    values = np.asarray(state, dtype=float)
    times = np.asarray(time, dtype=float)
    if values.ndim != 2 or values.shape[1] != 2 or times.ndim != 1:
        raise ValueError("state must be an (n, 2) array and time a 1D vector")
    if values.shape[0] != times.size or times.size < 5:
        raise ValueError("state and time need matching lengths with at least five samples")
    if not np.isfinite(values).all() or not np.isfinite(times).all():
        raise ValueError("state and time must contain only finite values")
    if np.any(values <= 0) or np.any(np.diff(times) <= 0):
        raise ValueError("population states must be positive and time strictly increasing")

    derivative = np.gradient(values, times, axis=0, edge_order=2)
    prey, predator = values[:, 0], values[:, 1]
    interaction = prey * predator

    prey_design = np.column_stack((prey, -interaction))
    predator_design = np.column_stack((-predator, interaction))
    prey_coef, *_ = np.linalg.lstsq(prey_design, derivative[:, 0], rcond=None)
    predator_coef, *_ = np.linalg.lstsq(predator_design, derivative[:, 1], rcond=None)

    prey_residual = derivative[:, 0] - prey_design @ prey_coef
    predator_residual = derivative[:, 1] - predator_design @ predator_coef

    def diagnostics(design, residual, target):
        rss = float(residual @ residual)
        centered = float(np.sum((target - target.mean()) ** 2))
        return {
            "rmse": float(np.sqrt(rss / target.size)),
            "r2_in_sample": 1.0 - rss / centered if centered else None,
            "design_rank": int(np.linalg.matrix_rank(design)),
            "design_columns": int(design.shape[1]),
            "condition_number": float(np.linalg.cond(design)),
        }

    parameters = {
        "alpha": float(prey_coef[0]),
        "beta": float(prey_coef[1]),
        "gamma": float(predator_coef[0]),
        "delta": float(predator_coef[1]),
    }
    warnings = [
        "Finite-difference derivatives amplify measurement noise; smooth or replicate data using a predeclared method.",
        "Estimates assume the Lotka-Volterra model form and do not establish that it describes a real ecosystem.",
        "In-sample fit is not independent validation or evidence of causal interaction.",
    ]
    if min(parameters.values()) <= 0:
        warnings.append("At least one estimated rate parameter is non-positive; inspect model fit and data suitability.")
    return {
        "report": "lifeos-lotka-volterra-parameter-estimation-v1",
        "model": "dx/dt = alpha*x - beta*x*y; dy/dt = delta*x*y - gamma*y",
        "parameters": parameters,
        "n_samples": int(times.size),
        "time_span": [float(times[0]), float(times[-1])],
        "prey_equation_diagnostics": diagnostics(prey_design, prey_residual, derivative[:, 0]),
        "predator_equation_diagnostics": diagnostics(predator_design, predator_residual, derivative[:, 1]),
        "warnings": warnings,
    }
