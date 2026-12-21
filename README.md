# SAYANOX LIFEOS

**Living Intelligence & Adaptive Systems Research Engine**

LIFEOS is an open-source, local-first research toolkit for reproducible experiments on complex adaptive systems. Version 0.3 adds a NumPy-only local-polynomial derivative estimator for experiments with measurement noise.

> Research preview: results are exploratory model outputs, not established scientific discoveries. Regression does not establish causality. Equation recovery depends on data quality, sampling, noise, assumptions, and identifiability.

## Quick start

Requires Python 3.11+.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"
    pytest

Generate synthetic predator–prey data:

    lifeos simulate --steps 500 --dt 0.02 --output artifacts/lotka_volterra.csv

Fit an exploratory model:

    lifeos discover --input artifacts/lotka_volterra.csv --target prey --output artifacts/prey_model.json

Run with local-polynomial derivative estimation:

    lifeos benchmark --trajectories 8 --steps 400 --noise-std 0.02 --derivative-method local_polynomial --derivative-window 9 --seed 7 --output artifacts/benchmark.json

Compare with the finite-difference baseline:

    lifeos benchmark --trajectories 8 --steps 400 --noise-std 0.02 --derivative-method gradient --seed 7 --output artifacts/gradient.json

## Derivative estimators

- local_polynomial (default): moving local least-squares polynomial fit; supports irregular timestamps and uses NumPy only.
- gradient: NumPy finite-difference baseline.

The local-polynomial window must be odd. Window size trades variance against smoothing bias; it should be selected before examining test results and recorded. Smoothing is not guaranteed to improve every signal.

## Scientific safeguards

- Synthetic data is identified as synthetic.
- Train/test splitting is performed by trajectory, not individual time points.
- Derivative estimates depend on sampling, noise, window size, and polynomial degree.
- Held-out vector-field error is distinct from training fit.
- Causal claims require defensible identification assumptions.
- Record provenance, parameters, splits, metrics, and limitations.
- Do not claim novelty without literature review and independent validation.

## Current scope

- Numeric CSV validation and deterministic RK4 Lotka–Volterra simulator.
- Sparse polynomial regression baseline.
- Reproducible noisy, multi-trajectory benchmark.
- Local-polynomial and finite-difference derivative estimators.
- Trajectory-level holdout evaluation and JSON reports.
- CLI, unit tests, and GitHub Actions CI.

## Roadmap

1. Reproducible baselines and trajectory-holdout benchmark.
2. Noise-aware derivative estimators (current).
3. Benchmark suite across multiple dynamical systems.
4. Uncertainty estimation and sensitivity analysis.
5. Public-data case studies and independent replication.

## License

Apache-2.0. See LICENSE.
