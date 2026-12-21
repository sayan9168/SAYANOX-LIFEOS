"""Multi-system, trajectory-holdout benchmark for sparse equation discovery."""
from __future__ import annotations

import numpy as np

from lifeos.derivatives import local_polynomial_derivative
from lifeos.discovery import polynomial_library, sparse_fit
from lifeos.systems import SYSTEMS, initial_condition, simulate_system, vector_field


def run_benchmark(system: str = "lotka_volterra", trajectories: int = 8,
                  steps: int = 400, dt: float = 0.02, noise_std: float = 0.02,
                  train_fraction: float = 0.75, seed: int = 7, degree: int = 2,
                  threshold: float = 0.05, derivative_method: str = "local_polynomial",
                  derivative_window: int = 9) -> dict:
    """Fit on noisy training trajectories and evaluate unseen clean trajectories."""
    if system not in SYSTEMS:
        raise ValueError(f"system must be one of: {', '.join(SYSTEMS)}")
    if trajectories < 4 or steps < 5:
        raise ValueError("trajectories must be >= 4 and steps must be >= 5")
    if not np.isfinite(dt) or dt <= 0:
        raise ValueError("dt must be finite and positive")
    if not np.isfinite(noise_std) or noise_std < 0:
        raise ValueError("noise_std must be finite and non-negative")
    if not 0.5 <= train_fraction < 1.0:
        raise ValueError("train_fraction must be in [0.5, 1)")
    if degree < 1 or degree > 5 or not np.isfinite(threshold) or threshold < 0:
        raise ValueError("degree must be 1..5 and threshold non-negative")
    if derivative_method not in {"local_polynomial", "gradient"}:
        raise ValueError("derivative_method must be local_polynomial or gradient")
    if derivative_method == "local_polynomial" and (
        derivative_window % 2 != 1 or derivative_window > steps or derivative_window < 5
    ):
        raise ValueError("derivative_window must be odd, >= 5, and <= steps")

    rng = np.random.default_rng(seed)
    records = []
    for index in range(trajectories):
        time, clean = simulate_system(
            system, initial_condition(system, index), steps=steps, dt=dt
        )
        observed = clean + rng.normal(0.0, noise_std, clean.shape)
        if derivative_method == "local_polynomial":
            estimated = local_polynomial_derivative(
                time, observed, window=derivative_window, degree=2
            )
        else:
            estimated = np.gradient(observed, time, axis=0)
        truth = np.vstack([vector_field(system, row) for row in clean])
        records.append((observed, estimated, clean, truth))

    order = rng.permutation(trajectories)
    train_count = max(2, min(trajectories - 2, int(trajectories * train_fraction)))
    train_ids, test_ids = order[:train_count], order[train_count:]
    train_x = np.concatenate([records[i][0] for i in train_ids])
    train_y = np.concatenate([records[i][1] for i in train_ids])
    dimensions = train_x.shape[1]
    test_designs = []
    for i in test_ids:
        test_designs.append((records[i][2], records[i][3]))

    design_test, names = polynomial_library(
        np.concatenate([item[0] for item in test_designs]), degree
    )
    test_truth = np.concatenate([item[1] for item in test_designs])
    predictions = []
    for target_index in range(dimensions):
        fitted = sparse_fit(train_x, train_y[:, target_index], degree, threshold)
        coefficients = {item["term"]: item["coefficient"] for item in fitted["terms"]}
        coefficient_vector = np.asarray([coefficients.get(name, 0.0) for name in names])
        predictions.append(design_test @ coefficient_vector)
    predicted = np.column_stack(predictions)

    per_trajectory = []
    offset = 0
    for trajectory_id in test_ids:
        clean, truth = records[trajectory_id][2], records[trajectory_id][3]
        length = clean.shape[0]
        error = predicted[offset:offset + length] - truth
        offset += length
        per_target = {}
        for target_index in range(dimensions):
            per_target[f"x{target_index + 1}"] = float(
                np.sqrt(np.mean(error[:, target_index] ** 2))
            )
        per_trajectory.append({"trajectory_id": int(trajectory_id), "rmse": per_target})

    metrics = []
    for target_index in range(dimensions):
        truth = test_truth[:, target_index]
        error = predicted[:, target_index] - truth
        rmse = float(np.sqrt(np.mean(error ** 2)))
        scale = float(np.sqrt(np.mean(truth ** 2)))
        trajectory_values = np.asarray([
            row["rmse"][f"x{target_index + 1}"] for row in per_trajectory
        ])
        metrics.append({
            "target": f"x{target_index + 1}",
            "held_out_vector_field_rmse": rmse,
            "relative_rmse": rmse / scale if scale > 0 else None,
            "test_trajectory_rmse_mean": float(np.mean(trajectory_values)),
            "test_trajectory_rmse_std": float(np.std(trajectory_values, ddof=1))
                if trajectory_values.size > 1 else None,
        })

    return {
        "benchmark": "lifeos-multi-system-trajectory-holdout-v0.4",
        "system": system,
        "seed": seed,
        "configuration": {
            "trajectories": trajectories, "steps_per_trajectory": steps, "dt": dt,
            "noise_std": noise_std, "train_fraction": train_fraction, "degree": degree,
            "threshold": threshold, "derivative_method": derivative_method,
            "derivative_window": derivative_window if derivative_method == "local_polynomial" else None,
        },
        "split": {
            "train_trajectory_ids": [int(i) for i in train_ids],
            "test_trajectory_ids": [int(i) for i in test_ids],
            "train_trajectories": int(train_ids.size),
            "test_trajectories": int(test_ids.size),
        },
        "metrics": metrics,
        "per_test_trajectory": per_trajectory,
        "method": {
            "integrator": "fixed-step classical RK4",
            "derivative_estimator": derivative_method,
            "evaluation": "analytic vector field on held-out clean states",
            "split_unit": "whole trajectory",
        },
        "limitations": [
            "All current systems are synthetic mathematical benchmarks.",
            "The candidate polynomial feature family may contain the known equations.",
            "Lorenz dynamics are sensitive to numerical integration and initial conditions.",
            "Trajectory-level RMSE spread is descriptive, not a calibrated confidence interval.",
            "Noise, sampling interval, smoothing window, threshold, and identifiability affect results.",
            "Regression metrics do not establish causality, real-world validity, or scientific novelty.",
        ],
    }
