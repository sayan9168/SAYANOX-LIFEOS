"""Small, explicit library of benchmark dynamical systems."""
from __future__ import annotations

import numpy as np


SYSTEMS = ("lotka_volterra", "logistic", "lorenz")


def vector_field(name: str, state: np.ndarray) -> np.ndarray:
    """Evaluate a benchmark system's deterministic vector field."""
    z = np.asarray(state, dtype=float)
    if z.ndim != 1 or not np.all(np.isfinite(z)):
        raise ValueError("state must be a finite one-dimensional vector")
    if name == "lotka_volterra":
        if z.size != 2:
            raise ValueError("lotka_volterra requires 2 state variables")
        prey, predator = z
        return np.asarray([1.1 * prey - 0.4 * prey * predator,
                           0.1 * prey * predator - 0.4 * predator])
    if name == "logistic":
        if z.size != 1:
            raise ValueError("logistic requires 1 state variable")
        population = z[0]
        return np.asarray([0.8 * population * (1.0 - population / 10.0)])
    if name == "lorenz":
        if z.size != 3:
            raise ValueError("lorenz requires 3 state variables")
        x, y, zed = z
        return np.asarray([10.0 * (y - x), x * (28.0 - zed) - y,
                           x * y - (8.0 / 3.0) * zed])
    raise ValueError(f"unknown system: {name}")


def simulate_system(name: str, initial_state: np.ndarray, steps: int = 400,
                    dt: float = 0.02) -> tuple[np.ndarray, np.ndarray]:
    """Integrate a registered system with fixed-step fourth-order Runge–Kutta."""
    initial = np.asarray(initial_state, dtype=float)
    if initial.ndim != 1 or not initial.size or not np.all(np.isfinite(initial)):
        raise ValueError("initial_state must be a finite one-dimensional vector")
    if steps < 3 or not np.isfinite(dt) or dt <= 0:
        raise ValueError("steps must be >= 3 and dt must be finite and positive")
    vector_field(name, initial)
    states = np.empty((steps, initial.size), dtype=float)
    states[0] = initial
    for index in range(1, steps):
        current = states[index - 1]
        k1 = vector_field(name, current)
        k2 = vector_field(name, current + dt * k1 / 2.0)
        k3 = vector_field(name, current + dt * k2 / 2.0)
        k4 = vector_field(name, current + dt * k3)
        states[index] = current + dt * (k1 + 2*k2 + 2*k3 + k4) / 6.0
        if not np.all(np.isfinite(states[index])):
            raise FloatingPointError("simulation diverged; reduce dt or steps")
    return np.arange(steps, dtype=float) * dt, states


def initial_condition(name: str, index: int) -> np.ndarray:
    """Return deterministic, varied initial conditions for benchmark replicates."""
    if index < 0:
        raise ValueError("index must be non-negative")
    if name == "lotka_volterra":
        return np.asarray([7.0 + (index % 4) * 1.7,
                           3.0 + (index // 4) * 1.4 + (index % 3) * 0.35])
    if name == "logistic":
        return np.asarray([1.5 + (index % 7) * 1.0])
    if name == "lorenz":
        return np.asarray([1.0 + 0.08 * index, 1.0, 1.0 + 0.03 * index])
    raise ValueError(f"unknown system: {name}")
