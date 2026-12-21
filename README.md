# SAYANOX LIFEOS

**Living Intelligence & Adaptive Systems Research Engine**

LIFEOS is an open-source, local-first toolkit for reproducible experiments on dynamical systems and exploratory equation discovery.

> Research preview: benchmark outputs are exploratory mathematical results, not established scientific discoveries. Regression does not establish causality or real-world validity.

## Install

Requires Python 3.11+.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"
    pytest
    ruff check src tests

## Workflows

Generate synthetic data:

    lifeos simulate --steps 500 --dt 0.02 --output data.csv

Evaluate synthetic benchmark:

    lifeos benchmark --system lotka_volterra --trajectories 8 --steps 400 --noise-std 0.02 --seed 7 --output artifacts/benchmark.json

Assess dataset:

    lifeos assess --input observations.csv --output artifacts/data-quality.json

Expanding-window forward validation:

    lifeos forecast-validate --input observations.csv --target prey --folds 5 --degree 2 --threshold 0.05 --output artifacts/forward.json

Each training window strictly precedes its test block. This does not solve temporal dependence, distribution shift or hyperparameter-selection bias. Keep a final untouched test period for confirmatory claims.

Export HTML:

    lifeos report --input artifacts/forward.json --output artifacts/forward.html

Register and audit artifacts:

    lifeos register --report artifacts/forward.json --name forward-baseline --dataset observations.csv --registry experiments/registry.json
    lifeos audit-registry --registry experiments/registry.json --output artifacts/integrity.json

A matching hash confirms byte equality, not authenticity or scientific correctness. Missing artifacts are unverifiable. Serialize concurrent registry writes.

## Included systems

| System | State dimension | Model |
|---|---:|---|
| lotka_volterra | 2 | Predator–prey interaction |
| logistic | 1 | Logistic population growth |
| lorenz | 3 | Lorenz chaotic system |

All systems are deterministic synthetic benchmarks using fixed-step RK4.

## Scientific safeguards

- Whole trajectories are separated in the simulator benchmark.
- Synthetic benchmark performance does not validate field observations or scientific novelty.
- AIC/BIC do not replace independent predictive validation.
- Blocked K-fold may train on observations later than a held-out block.
- Forward-chaining uses only earlier observations for each test block.
- Repeated-seed quantiles are empirical summaries, not calibrated confidence intervals.
- Dataset structural checks require domain interpretation.
- Provenance fingerprints do not prove authenticity.

See docs/API.md and docs/RESEARCH_PROTOCOL.md. Apache-2.0; see LICENSE.
