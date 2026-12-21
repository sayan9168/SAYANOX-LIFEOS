# SAYANOX LIFEOS

**Living Intelligence & Adaptive Systems Research Engine**

LIFEOS is an open-source, local-first research toolkit for reproducible experiments on complex adaptive systems. This research preview includes numeric CSV validation, a deterministic Lotka–Volterra simulator, an exploratory sparse polynomial regression baseline, a CLI, tests, and CI.

> Research preview: outputs are exploratory model results, not established scientific discoveries. Regression does not establish causality. Equation recovery depends on data quality, sampling, noise, assumptions, and identifiability.

## Quick start

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

Generate synthetic predator–prey data:

```bash
lifeos simulate --steps 500 --dt 0.02 --output artifacts/lotka_volterra.csv
```

Fit an exploratory model for prey change:

```bash
lifeos discover --input artifacts/lotka_volterra.csv --target prey --output artifacts/prey_model.json
```

The discovery baseline estimates derivatives with finite differences and fits a polynomial feature library. Validate on independent trajectories and held-out data before drawing conclusions.

## Scientific safeguards

- Synthetic data is identified as synthetic.
- Derivative estimates are sensitive to sampling and noise.
- Prefer trajectory-level holdouts to avoid temporal leakage.
- Causal claims require defensible identification assumptions.
- Record provenance, parameters, splits, metrics, and limitations.
- Do not claim novelty without literature review and independent validation.

## Roadmap

1. Reproducible baselines (current).
2. Noise-aware derivative estimation and trajectory-level evaluation.
3. Dynamical-system benchmark suite.
4. Causal discovery workflows with documented assumptions.
5. Uncertainty quantification and public-data case studies.

## License

Apache-2.0. See [LICENSE](LICENSE).
