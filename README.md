# SAYANOX LIFEOS

**Living Intelligence & Adaptive Systems Research Engine**

LIFEOS is an open-source, local-first toolkit for reproducible experiments on dynamical systems and exploratory equation discovery.

> Research preview: benchmark outputs are exploratory mathematical results, not established scientific discoveries. Regression does not establish causality or real-world validity.

## Quick start

Requires Python 3.11+.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"
    pytest

Run the default Lotka–Volterra benchmark:

    lifeos benchmark --system lotka_volterra --trajectories 8 --steps 400 --noise-std 0.02 --seed 7 --output artifacts/lotka.json

Run logistic population growth:

    lifeos benchmark --system logistic --trajectories 8 --steps 400 --noise-std 0.02 --seed 7 --output artifacts/logistic.json

Run the Lorenz chaotic system (a smaller time step is recommended):

    lifeos benchmark --system lorenz --dt 0.005 --trajectories 8 --steps 400 --noise-std 0.01 --seed 7 --output artifacts/lorenz.json

Compare derivative estimators with --derivative-method local_polynomial or --derivative-method gradient. The local-polynomial window must be odd and at least 5.

## Included systems

| System | State dimension | Model |
|---|---:|---|
| lotka_volterra | 2 | Predator–prey interaction |
| logistic | 1 | Logistic population growth |
| lorenz | 3 | Lorenz chaotic system |

All systems are generated with deterministic initial-condition schedules and integrated using fixed-step classical RK4. These are synthetic benchmarks with known vector fields.

## Evaluation design

- Seeded measurement noise is added to training observations.
- Entire trajectories, not individual time points, are assigned to train or test.
- Sparse polynomial regression is fitted on training trajectories only.
- Evaluation uses the analytic vector field at clean held-out states.
- Reports include per-target RMSE, relative RMSE, per-test-trajectory RMSE, and the across-test-trajectory mean and standard deviation.
- The trajectory-level standard deviation is descriptive spread, not a confidence interval.

## Scientific safeguards and limitations

- The polynomial feature family can contain the known benchmark equations.
- Lorenz trajectories are sensitive to initial conditions and numerical integration.
- Smoothing may reduce variance while increasing bias.
- Results depend on noise, sampling interval, window, threshold, and identifiability.
- These synthetic tests do not validate field data, causal claims, or scientific novelty.
- Repeat across seeds and pre-specify analysis settings before comparing results.

## Current scope

- Deterministic RK4 simulators for three dynamical systems.
- Local-polynomial and finite-difference derivative estimators.
- Sparse polynomial regression baseline.
- Reproducible trajectory-level holdout benchmarks.
- Per-trajectory evaluation spread and JSON provenance.
- Numeric CSV validation, CLI, tests, and GitHub Actions CI.

## License

Apache-2.0. See LICENSE.
