"""Deterministic Lotka–Volterra simulation using RK4."""
from __future__ import annotations
import numpy as np


def lotka_volterra(steps: int = 500, dt: float = 0.02, alpha: float = 1.1,
                   beta: float = 0.4, delta: float = 0.1, gamma: float = 0.4,
                   prey0: float = 10.0, predator0: float = 5.0) -> dict[str, np.ndarray]:
    """Integrate dx=alpha*x-beta*x*y; dy=delta*x*y-gamma*y."""
    if steps < 2:
        raise ValueError("steps must be at least 2")
    params = np.asarray([dt, alpha, beta, delta, gamma, prey0, predator0], dtype=float)
    if not np.all(np.isfinite(params)) or np.any(params <= 0):
        raise ValueError("dt, parameters, and initial populations must be finite and positive")

    def rhs(z: np.ndarray) -> np.ndarray:
        x, y = z
        return np.asarray([alpha*x-beta*x*y, delta*x*y-gamma*y])

    states = np.empty((steps, 2), dtype=float)
    states[0] = [prey0, predator0]
    for i in range(1, steps):
        z = states[i-1]
        k1 = rhs(z)
        k2 = rhs(z + dt*k1/2)
        k3 = rhs(z + dt*k2/2)
        k4 = rhs(z + dt*k3)
        states[i] = z + dt*(k1+2*k2+2*k3+k4)/6
        if not np.all(np.isfinite(states[i])):
            raise FloatingPointError("simulation diverged; reduce dt or steps")
    return {"time": np.arange(steps)*dt, "prey": states[:, 0], "predator": states[:, 1]}
