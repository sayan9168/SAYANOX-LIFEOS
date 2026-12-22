# Changelog

## Unreleased — v1.2 development
- Added one-factor-at-a-time benchmark ablation analysis with baseline comparison, per-target metrics, RMSE deltas, CLI support and validation tests.
- Added bounded Cartesian hyperparameter search for synthetic benchmarks, trial caps, deterministic tie-breaking, per-target metrics, CLI support and tests.
- Fixed orchestration lint findings while retaining explicit runner-failure records.
- Added an exploratory Lotka–Volterra parameter estimator using finite-difference derivatives and linear least squares.
- Added identifiability/conditioning diagnostics, residual metrics, CLI workflow and tests.
- Explicitly documents noise sensitivity and model-assumption limitations.
- Added local Jacobian eigenvalue analysis for the Lotka–Volterra coexistence equilibrium, with neutral-center interpretation and CLI support.
- Corrected invalid-input test to check non-positive population states.
- Added logistic-map bifurcation sweeps, orbit samples and finite-time Lyapunov diagnostics with CLI commands and limitations.
- Added generic fixed-step Euler/RK4 ODE solver API and solver comparison diagnostics with strict input validation.


All notable project changes are documented here. This project uses versioning to identify software releases.

## 1.1.0 — Research engine upgrade
- Added tentative hypothesis proposals with assumptions, evidence fingerprints and falsification criteria.
- Added bounded symbolic expression search with a seeded held-out evaluation and complexity penalty.
- Added bootstrap intervals, paired permutation testing, descriptive report comparison, dataset fingerprints, and deterministic reproducibility bundles.
- Added model competition, configurable feature functions, conditioning diagnostics, and research CLI workflows.
- Added architecture, API, and research protocol documentation. Outputs remain exploratory and do not assert causal or scientific findings.

## 1.0.0 — Research Preview
- Deterministic synthetic dynamical-system simulation with RK4.
- Sparse polynomial equation discovery and model comparison.
- Benchmarks for Lotka–Volterra, logistic growth, and Lorenz systems.
- Repeated-seed robustness, sensitivity analysis, blocked and forward-chaining validation, and residual diagnostics.
- Dataset assessment, HTML report export, provenance registry, split-conformal intervals, registry integrity audit, CLI, tests, and CI.
- Synthetic recovery is not evidence of real-world validity or scientific novelty; hashes establish byte equality, not authenticity.

Archived software record: [DOI 10.5281/zenodo.25472041](https://doi.org/10.5281/zenodo.25472041). Version-specific citation metadata is in `CITATION.cff` and `docs/CITATION.md`.
