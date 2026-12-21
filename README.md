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

Logistic and Lorenz systems are also supported. Use a smaller time step for Lorenz, such as `--dt 0.005`.

## v0.5 research features

- Repeated-seed robustness summaries: mean, sample standard deviation, median and empirical quantiles.
- Noise and sparse-fit threshold sensitivity sweeps.
- Empirical quantiles describe selected runs only; they are not calibrated confidence intervals.

## v0.6 model validation features

### Sparse model selection

    lifeos model-select --input data.csv --target prey --degree 2 --thresholds 0.001,0.01,0.05,0.1 --output artifacts/model-selection.json

The report compares active-term count, in-sample RMSE, R², AIC and BIC. The selected threshold minimizes BIC, with AIC as tie-breaker. This is a fitting-data diagnostic, not unbiased predictive validation; use an independent holdout or nested validation for that.

### Equation recovery scoring

When ground truth is independently known:

    from lifeos.validation import equation_recovery_metrics
    result = equation_recovery_metrics(
        {"1": 2.0, "x1": 3.0},
        [{"term": "1", "coefficient": 2.0}, {"term": "x1", "coefficient": 3.0}],
    )

This reports support precision, recall, F1, false positives/negatives and coefficient RMSE over the union of active terms. Do not use it when ground truth is unknown.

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
- Reports include per-target RMSE, relative RMSE and per-test-trajectory RMSE.

## Scientific safeguards and limitations

- The polynomial feature family can contain the known benchmark equations.
- AIC/BIC are computed on supplied fitting data and do not replace held-out validation.
- Lorenz trajectories are sensitive to initial conditions and numerical integration.
- Repeated-seed quantiles are not calibrated confidence intervals.
- Synthetic tests do not validate field data, causal claims or scientific novelty.

## Current scope

- Three deterministic RK4 dynamical-system simulators.
- Local-polynomial and finite-difference derivative estimators.
- Sparse polynomial regression and trajectory-holdout benchmarks.
- Repeated-seed robustness and noise/threshold sensitivity.
- AIC/BIC model comparison and known-equation support recovery scoring.
- Numeric CSV validation, JSON reports, CLI, tests and GitHub Actions CI.

## License

Apache-2.0. See LICENSE.
