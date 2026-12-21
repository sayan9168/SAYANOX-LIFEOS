# SAYANOX LIFEOS

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25472041.svg)](https://doi.org/10.5281/zenodo.25472041)

**Living Intelligence & Adaptive Systems Research Engine**

[![CI](https://github.com/sayan9168/SAYANOX-LIFEOS/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/sayan9168/SAYANOX-LIFEOS/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)

LIFEOS is an open-source, local-first toolkit for reproducible experiments on dynamical systems and exploratory equation discovery.

> **Research Preview:** benchmark outputs are exploratory mathematical results, not established scientific discoveries. Regression does not establish causality or real-world validity.

## Quick start

Requires Python 3.11+.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"
    pytest

## Benchmark and validation

    lifeos benchmark --system lotka_volterra --trajectories 8 --steps 400 --noise-std 0.02 --seed 7 --output artifacts/lotka.json
    lifeos validate --input data.csv --target prey --degree 2 --threshold 0.05 --folds 5 --bootstrap 1000 --seed 7 --output artifacts/validation.json

Blocked K-fold is not forward-time forecasting. For forecasting claims, use a predeclared forward-time holdout.

## Dataset quality assessment

    lifeos assess --input data.csv --output artifacts/data-quality.json

The structural audit reports numeric column ranges, means, spread, unique counts, constant columns, duplicate complete rows and basic time ordering when a `time` column exists. The strict CSV loader rejects missing, non-numeric and non-finite values. This is not a domain-specific quality certification.

## Forward validation and uncertainty intervals

    lifeos forecast-validate --input data.csv --target prey --folds 5 --output artifacts/forward.json

Each test block is evaluated using an expanding training window containing only earlier rows. The exported out-of-fold residuals can be used for a split-conformal interval:

    lifeos interval --calibration-report artifacts/forward.json --predictions "1.2,1.5,1.7" --alpha 0.1 --output artifacts/intervals.json

The interval is a symmetric absolute-residual split-conformal construction. Its nominal coverage relies on exchangeability between calibration residuals and future errors; temporal dependence and distribution shift can invalidate that assumption. Use a chronologically separate calibration period and do not treat these intervals as guaranteed time-series coverage.

## Registry integrity audit

    lifeos audit-registry --registry experiments/registry.json --output artifacts/integrity.json

Available artifacts are checked against stored SHA-256 fingerprints. Missing files are marked unverifiable, and modified files are mismatches. A matching hash is not proof of authenticity.

## HTML research report export

    lifeos report --input artifacts/validation.json --output artifacts/validation.html

The exporter creates a self-contained HTML document and escapes report content before embedding it.

## Experiment provenance

    lifeos register --report artifacts/validation.json --name "prey-validation" --dataset data.csv --registry experiments/registry.json --metadata '{"seed":7}'
    lifeos experiments --registry experiments/registry.json

The local registry stores deterministic experiment IDs and SHA-256 report/dataset fingerprints. It is a single-writer JSON file, not a transactional multi-user database. Hashes do not prove authenticity or scientific correctness.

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
- Dataset structural checks require domain interpretation.
- Provenance fingerprints do not prove data authenticity.

## Cite this software

If you use SAYANOX LIFEOS in research, cite the archived software record:

**DOI:** [10.5281/zenodo.25472041](https://doi.org/10.5281/zenodo.25472041)

Machine-readable citation metadata is provided in [CITATION.cff](CITATION.cff). See the [citation and reproducibility guide](docs/CITATION.md) and [changelog](CHANGELOG.md). Use the creator list, publication date, and version-specific citation displayed by Zenodo for the exact archived record.

## License

Apache-2.0. See [LICENSE](LICENSE).
