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

## Statistical validation

    lifeos validate --input data.csv --target prey --degree 2 --threshold 0.05 --folds 5 --bootstrap 1000 --seed 7 --output artifacts/validation.json

Blocked K-fold is not forward-time forecasting. For forecasting claims, use a predeclared forward-time holdout. Bootstrap intervals are residual-resampling summaries for the mean, not prediction intervals.

## v0.8 experiment provenance

Register an existing JSON report and optionally fingerprint its source dataset:

    lifeos register --report artifacts/validation.json --name "prey-validation" --dataset data.csv --registry experiments/registry.json --metadata '{"seed":7,"study":"pilot-01"}'

List registered experiments:

    lifeos experiments --registry experiments/registry.json

The registry records a deterministic experiment ID, SHA-256 report and dataset fingerprints, metadata, report type and registration timestamp. Re-registering an identical report/name/dataset/metadata combination is idempotent.

The registry is a local JSON file. It is not a transactional multi-user database: concurrent writers should be serialized, and files should be backed up. A SHA-256 fingerprint detects content changes but does not prove data authenticity or scientific correctness.

## Included systems

| System | State dimension | Model |
|---|---:|---|
| lotka_volterra | 2 | Predator–prey interaction |
| logistic | 1 | Logistic population growth |
| lorenz | 3 | Lorenz chaotic system |

All systems are deterministic synthetic benchmarks using fixed-step RK4.

## Scientific safeguards

- Whole trajectories are separated in the simulator benchmark.
- Synthetic benchmark performance does not validate field data or scientific novelty.
- AIC/BIC do not replace independent predictive validation.
- Blocked K-fold may train on observations later than a held-out block.
- Repeated-seed quantiles are empirical summaries, not calibrated confidence intervals.
- Registry hashes provide provenance fingerprints, not authenticity guarantees.

## License

Apache-2.0. See LICENSE.
