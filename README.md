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

- Sparse model comparison using AIC/BIC on supplied fitting data.
- Known-equation support recovery scoring with precision, recall, F1 and coefficient error.
- AIC/BIC do not replace independent predictive validation.

## v0.7 statistical validation

Run contiguous blocked cross-validation and residual diagnostics:

    lifeos validate --input data.csv --target prey --degree 2 --threshold 0.05 --folds 5 --bootstrap 1000 --seed 7 --output artifacts/validation.json

The CSV must contain uniformly sampled, increasing `time` plus `prey` and `predator` columns. The command estimates the target derivative using `numpy.gradient`, then reports fold RMSE, a training-mean baseline, test R², active-term counts and out-of-fold residual diagnostics.

Residual summaries include mean, spread, median, lag-1 autocorrelation, moment skewness, excess kurtosis and a descriptive Durbin–Watson statistic. A seeded percentile bootstrap summarizes uncertainty in the residual mean.

**Important:** blocked K-fold trains on all rows outside each held-out block, including rows later in time. It is not forward forecasting. For forecasting claims, use a predeclared forward-time holdout. If thresholds or model families are tuned, use nested validation or a separate untouched test set. Bootstrap intervals assume the residual resampling scheme is meaningful; autocorrelation can invalidate naive iid interpretations.

## Included systems

| System | State dimension | Model |
|---|---:|---|
| lotka_volterra | 2 | Predator–prey interaction |
| logistic | 1 | Logistic population growth |
| lorenz | 3 | Lorenz chaotic system |

All systems use deterministic initial-condition schedules and fixed-step classical RK4. They are synthetic benchmarks with known vector fields.

## Evaluation design

- Seeded measurement noise is added to observed training trajectories.
- Entire trajectories, not individual time points, are assigned to train or test in the simulator benchmark.
- Sparse polynomial regression is fitted on training trajectories only.
- Evaluation uses the analytic vector field at clean held-out states.
- Reports include per-target RMSE, relative RMSE and per-test-trajectory RMSE.

## Scientific safeguards and limitations

- The polynomial feature family can contain the known benchmark equations.
- AIC/BIC are computed on supplied fitting data and do not replace held-out validation.
- Lorenz trajectories are sensitive to initial conditions and numerical integration.
- Repeated-seed quantiles are not calibrated confidence intervals.
- Synthetic tests do not validate field data, causal claims or scientific novelty.
- Blocked K-fold is not a substitute for forward-time forecasting evaluation.

## Current scope

- Three deterministic RK4 dynamical-system simulators.
- Local-polynomial and finite-difference derivative estimators.
- Sparse polynomial regression and trajectory-holdout benchmarks.
- Repeated-seed robustness and noise/threshold sensitivity.
- AIC/BIC model comparison and known-equation support recovery scoring.
- Blocked cross-validation and residual diagnostics.
- Numeric CSV validation, JSON reports, CLI, tests and GitHub Actions CI.

## License

Apache-2.0. See LICENSE.
