# SAYANOX LIFEOS

**Living Intelligence & Adaptive Systems Research Engine**

LIFEOS is an open-source, local-first research toolkit for reproducible experiments on complex adaptive systems. Version 0.2 adds a trajectory-level benchmark for evaluating sparse equation-discovery baselines under measurement noise.

> Research preview: results are exploratory model outputs, not established scientific discoveries. Regression does not establish causality. Equation recovery depends on data quality, sampling, noise, assumptions, and identifiability.

## Quick start

Requires Python 3.11+.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"
    pytest

Generate synthetic predator–prey data:

    lifeos simulate --steps 500 --dt 0.02 --output artifacts/lotka_volterra.csv

Fit an exploratory model for prey change:

    lifeos discover --input artifacts/lotka_volterra.csv --target prey --output artifacts/prey_model.json

Run the trajectory-holdout benchmark:

    lifeos benchmark --trajectories 8 --steps 400 --noise-std 0.02 --seed 7 --output artifacts/benchmark.json

The benchmark generates multiple initial conditions, adds seeded Gaussian measurement noise, estimates derivatives using numpy.gradient, fits on complete training trajectories, and evaluates the learned vector field on held-out trajectories. It reports RMSE and relative RMSE for prey and predator derivatives.

## Scientific safeguards

- Synthetic data is identified as synthetic.
- Train/test splitting is performed by trajectory, not individual time points.
- Derivative estimates are sensitive to sampling and noise.
- Held-out vector-field error is distinct from training fit.
- Causal claims require defensible identification assumptions.
- Record provenance, parameters, splits, metrics, and limitations.
- Do not claim novelty without literature review and independent validation.

## Current scope

- Numeric CSV validation.
- Deterministic fourth-order Runge–Kutta Lotka–Volterra simulator.
- Sparse polynomial regression baseline.
- Reproducible noisy, multi-trajectory benchmark.
- Trajectory-level holdout evaluation and machine-readable JSON reports.
- CLI, unit tests, and GitHub Actions CI.

## Roadmap

1. Reproducible baselines and trajectory-holdout benchmark (current).
2. Noise-aware derivative estimators and uncertainty intervals.
3. Benchmark suite across multiple dynamical systems.
4. Causal discovery workflows with documented assumptions.
5. Public-data case studies and independent replication.

## License

Apache-2.0. See LICENSE.
