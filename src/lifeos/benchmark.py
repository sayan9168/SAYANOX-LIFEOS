"""Trajectory-level benchmark for sparse equation discovery."""
from __future__ import annotations
import numpy as np
from lifeos.discovery import polynomial_library, sparse_fit
from lifeos.simulation import lotka_volterra


def _vector_field(states: np.ndarray) -> np.ndarray:
    prey, predator = states[:, 0], states[:, 1]
    return np.column_stack((1.1 * prey - 0.4 * prey * predator,
                            0.1 * prey * predator - 0.4 * predator))


def run_benchmark(trajectories: int = 8, steps: int = 400, dt: float = 0.02,
                  noise_std: float = 0.02, train_fraction: float = 0.75,
                  seed: int = 7, degree: int = 2, threshold: float = 0.05) -> dict:
    """Fit on noisy training trajectories and score the vector field on held-out paths."""
    if trajectories < 3 or steps < 5:
        raise ValueError("trajectories must be >= 3 and steps must be >= 5")
    if not np.isfinite(dt) or dt <= 0:
        raise ValueError("dt must be finite and positive")
    if not np.isfinite(noise_std) or noise_std < 0:
        raise ValueError("noise_std must be finite and non-negative")
    if not 0.5 <= train_fraction < 1.0:
        raise ValueError("train_fraction must be in [0.5, 1)")
    if degree < 1 or degree > 5 or threshold < 0:
        raise ValueError("degree must be 1..5 and threshold non-negative")

    rng = np.random.default_rng(seed)
    records = []
    for index in range(trajectories):
        prey0 = 7.0 + (index % 4) * 1.7
        predator0 = 3.0 + (index // 4) * 1.4 + (index % 3) * 0.35
        result = lotka_volterra(steps=steps, dt=dt, prey0=prey0, predator0=predator0)
        clean = np.column_stack((result["prey"], result["predator"]))
        observed = clean + rng.normal(0.0, noise_std, clean.shape)
        estimated = np.column_stack((np.gradient(observed[:, 0], dt),
                                     np.gradient(observed[:, 1], dt)))
        records.append((observed, estimated, _vector_field(clean)))

    order = rng.permutation(trajectories)
    train_count = max(2, min(trajectories - 1, int(trajectories * train_fraction)))
    train_ids, test_ids = order[:train_count], order[train_count:]
    train_x = np.concatenate([records[i][0] for i in train_ids])
    train_y = np.concatenate([records[i][1] for i in train_ids])
    test_x = np.concatenate([records[i][0] for i in test_ids])
    test_truth = np.concatenate([records[i][2] for i in test_ids])

    design_test, names = polynomial_library(test_x, degree)
    outputs = []
    for target_index, target_name in enumerate(("prey", "predator")):
        fitted = sparse_fit(train_x, train_y[:, target_index], degree, threshold)
        coefficients = {item["term"]: item["coefficient"] for item in fitted["terms"]}
        design_test, names = polynomial_library(test_x, degree)
        coefficient_vector = np.asarray([coefficients.get(name, 0.0) for name in names])
        prediction = design_test @ coefficient_vector
        truth = test_truth[:, target_index]
        rmse = float(np.sqrt(np.mean((prediction - truth) ** 2)))
        scale = float(np.sqrt(np.mean(truth ** 2)))
        outputs.append({
            "target": target_name,
            "held_out_vector_field_rmse": rmse,
            "relative_rmse": rmse / scale if scale > 0 else None,
            "selected_terms": len(coefficients),
            "training_in_sample_r2": fitted["r2_in_sample"],
        })

    return {
        "benchmark": "lotka-volterra-trajectory-holdout-v1",
        "seed": seed,
        "configuration": {"trajectories": trajectories, "steps_per_trajectory": steps,
                          "dt": dt, "noise_std": noise_std, "train_fraction": train_fraction,
                          "degree": degree, "threshold": threshold},
        "split": {"train_trajectory_ids": [int(i) for i in train_ids],
                  "test_trajectory_ids": [int(i) for i in test_ids],
                  "train_trajectories": int(train_ids.size),
                  "test_trajectories": int(test_ids.size),
                  "train_samples": int(train_x.shape[0]),
                  "test_samples": int(test_x.shape[0])},
        "metrics": outputs,
        "method": {"derivative_estimator": "numpy.gradient on noisy observations",
                   "evaluation": "analytic vector field on held-out clean states",
                   "split_unit": "whole trajectory"},
        "limitations": [
            "Synthetic two-species system only; not evidence of real-world discovery.",
            "Finite differences amplify measurement noise, especially at small dt.",
            "The feature family contains the known ground-truth polynomial terms.",
            "Results depend on initial conditions, noise, threshold, and identifiability.",
            "Regression metrics do not establish causality or scientific novelty.",
        ],
    }
