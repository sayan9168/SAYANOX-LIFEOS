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

## Core benchmark

    lifeos benchmark --system lotka_volterra --trajectories 8 --steps 400 --noise-std 0.02 --seed 7 --output artifacts/lotka.json

Run logistic population growth:

    lifeos benchmark --system logistic --trajectories 8 --steps 400 --noise-std 0.02 --seed 7 --output artifacts/logistic.json

Run the Lorenz chaotic system (use a smaller time step):

    lifeos benchmark --system lorenz --dt 0.005 --trajectories 8 --steps 400 --noise-std 0.01 --seed 7 --output artifacts/lorenz.json

## v0.5 research features

### Repeated-seed robustness

Repeat a benchmark with independent seeds and summarize target-level RMSE:

    lifeos robustness --system logistic --seeds 7,17,27,37,47 --output artifacts/robustness.json

The report includes mean, sample standard deviation, median, empirical 2.5% and 97.5% quantiles, and each run's RMSE. These quantiles describe only the selected seeded runs; they are not calibrated confidence intervals.

### Noise and threshold sensitivity

Sweep measurement-noise and sparse-regression threshold settings:

    lifeos sensitivity --system logistic --noise-levels 0,0.01,0.02,0.05 --thresholds 0.01,0.05,0.1 --output artifacts/sensitivity.json

The output records every setting and its benchmark metrics. This is a deterministic parameter grid for exploration, not a probabilistic uncertainty estimate.

## Included systems

| System | State dimension | Model |
|---|---:|---|
| lotka_volterra | 2 | Predator–prey interaction |
| logistic | 1 | Logistic population growth |
| lorenz | 3 | Lorenz chaotic system |

All systems use deterministic initial-condition schedules and fixed-step classical RK4. They are synthetic benchmarks with known vector fields.

## Evaluation design

- Seeded measurement noise is added to observed training trajectories.
- Entire trajectories, not individual time points, are assigned to train or test.
- Sparse polynomial regression is fitted on training trajectories only.
- Evaluation uses the analytic vector field at clean held-out states.
- Reports include per-target RMSE, relative RMSE, and per-test-trajectory RMSE.
- Repeated-seed summaries describe run-to-run variation for the declared seeds.

## Scientific safeguards and limitations

- The polynomial feature family can contain the known benchmark equations.
- Lorenz trajectories are sensitive to initial conditions and numerical integration.
- Smoothing may reduce variance while increasing bias.
- Results depend on noise, sampling interval, window, threshold, and identifiability.
- Repeated-seed quantiles are not calibrated confidence intervals.
- Synthetic tests do not validate field data, causal claims, or scientific novelty.

## Current scope

- Three deterministic RK4 dynamical-system simulators.
- Local-polynomial and finite-difference derivative estimators.
- Sparse polynomial regression baseline.
- Whole-trajectory held-out benchmarks.
- Repeated-seed robustness summaries.
- Noise/threshold sensitivity sweeps.
- Numeric CSV validation, JSON reports, CLI, tests, and GitHub Actions CI.

## License

Apache-2.0. See LICENSE.
