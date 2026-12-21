"""Fixed-step numerical ODE solver laboratory."""
from __future__ import annotations
from collections.abc import Callable
import numpy as np

RHS = Callable[[float, np.ndarray], np.ndarray]

def integrate_ode(rhs: RHS, initial_state, t_span, step_size: float, method: str = "rk4") -> dict:
    """Integrate a vector ODE using fixed-step Euler or classical RK4."""
    if not callable(rhs):
        raise TypeError("rhs must be callable")
    state = np.asarray(initial_state, dtype=float)
    span = np.asarray(t_span, dtype=float)
    if state.ndim != 1 or state.size == 0 or not np.isfinite(state).all():
        raise ValueError("initial_state must be a non-empty finite 1D vector")
    if span.shape != (2,) or not np.isfinite(span).all() or span[1] <= span[0]:
        raise ValueError("t_span must contain finite increasing start and end values")
    if not np.isfinite(step_size) or step_size <= 0:
        raise ValueError("step_size must be finite and positive")
    if method not in {"euler", "rk4"}:
        raise ValueError("method must be 'euler' or 'rk4'")
    start, end = map(float, span)
    count = int(np.ceil((end - start) / step_size))
    times = np.empty(count + 1)
    states = np.empty((count + 1, state.size))
    times[0], states[0] = start, state
    def evaluate(t, z):
        value = np.asarray(rhs(float(t), z.copy()), dtype=float)
        if value.shape != state.shape or not np.isfinite(value).all():
            raise FloatingPointError("rhs must return a finite vector matching state shape")
        return value
    for index in range(count):
        t, z = times[index], states[index]
        h = min(float(step_size), end - t)
        if method == "euler":
            next_state = z + h * evaluate(t, z)
        else:
            k1 = evaluate(t, z)
            k2 = evaluate(t + h / 2, z + h * k1 / 2)
            k3 = evaluate(t + h / 2, z + h * k2 / 2)
            k4 = evaluate(t + h, z + h * k3)
            next_state = z + h * (k1 + 2*k2 + 2*k3 + k4) / 6
        if not np.isfinite(next_state).all():
            raise FloatingPointError("ODE integration diverged; reduce step_size")
        times[index + 1] = min(end, t + h)
        states[index + 1] = next_state
    return {"time": times, "state": states, "method": method,
            "step_size_requested": float(step_size), "steps": count, "final_time": float(times[-1])}

def compare_ode_solvers(rhs: RHS, initial_state, t_span, step_size: float) -> dict:
    """Compare Euler and RK4 on the same fixed time grid."""
    euler = integrate_ode(rhs, initial_state, t_span, step_size, "euler")
    rk4 = integrate_ode(rhs, initial_state, t_span, step_size, "rk4")
    difference = rk4["state"] - euler["state"]
    return {"report": "lifeos-ode-solver-comparison-v1",
            "time": rk4["time"].tolist(),
            "euler_final_state": euler["state"][-1].tolist(),
            "rk4_final_state": rk4["state"][-1].tolist(),
            "final_state_difference_rk4_minus_euler": difference[-1].tolist(),
            "trajectory_rmse": float(np.sqrt(np.mean(difference ** 2))),
            "steps": rk4["steps"], "step_size_requested": float(step_size),
            "warning": "Solver disagreement is not an error estimate; compare against analytic solutions or step-refinement studies."}
