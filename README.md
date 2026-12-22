[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25472041.svg)](https://doi.org/10.5281/zenodo.25472041)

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

## Benchmark and validation

    lifeos benchmark --system lotka_volterra --trajectories 8 --steps 400 --noise-std 0.02 --seed 7 --output artifacts/lotka.json
    lifeos validate --input data.csv --target prey --degree 2 --threshold 0.05 --folds 5 --bootstrap 1000 --seed 7 --output artifacts/validation.json

Blocked K-fold is not forward-time forecasting. For forecasting claims, use a predeclared forward-time holdout.

## Dataset quality assessment (v0.9)

    lifeos assess --input data.csv --output artifacts/data-quality.json

The structural audit reports numeric column ranges, means, spread, unique counts, constant columns, duplicate complete rows and basic time ordering when a `time` column exists. The strict CSV loader rejects missing, non-numeric and non-finite values. This is not a domain-specific quality certification.

## Forward validation and uncertainty intervals (v1.0)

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

## Experiment provenance (v0.8)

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

## Research engine extensions (v1.1)

The `lifeos.research` API adds an explicitly tentative, falsifiable hypothesis proposal; bounded symbolic expression search with a seeded held-out split; bootstrap intervals over supplied independent sampling units; descriptive report comparison; stable dataset fingerprints; and deterministic ZIP reproducibility bundles (`export_bundle` / `validate_bundle`). These helpers are Python APIs and do not imply automated scientific validation. Symbolic search uses a restricted arithmetic/trigonometric/exponential/log-absolute grammar, clips exponential inputs, and skips non-finite results. Its finite bounded search is not general symbolic regression. Bootstrap intervals require defensible independent sampling units; temporal dependence needs a dedicated design.

For an example: `from lifeos.research import symbolic_regression; result = symbolic_regression(X, y, seed=7)`. CLI workflows include `lifeos hypothesis --input data.csv --target prey --output artifacts/hypothesis.json`, `lifeos compete --input data.csv --target prey --seed 7 --output artifacts/competition.json`, `lifeos symbolic --input data.csv --target prey --output artifacts/symbolic.json`, `lifeos compare-reports --first a.json --second b.json --output comparison.json`, and `lifeos bundle --report a.json --configuration config.json --output experiment.zip` followed by `lifeos validate-bundle --input experiment.zip --output validation.json`. The competition split is row-wise random and therefore must not be applied to time-dependent data as a forecasting estimate.

## Parameter estimation (v1.2 research extension)

Estimate Lotka–Volterra rate parameters from a CSV containing `time`, `prey`, and `predator` columns:

    lifeos estimate-parameters --input data.csv --output artifacts/parameter-estimates.json

The estimator uses finite-difference derivatives and linear least squares for the model `dx/dt = alpha*x - beta*x*y`, `dy/dt = delta*x*y - gamma*y`. It reports design rank, condition number, in-sample residual metrics and explicit limitations. Derivative noise, model misspecification and non-identifiability can make estimates unreliable; this is not evidence of real-world ecological validity or causality.

## Local stability analysis (v1.2 research extension)

For positive Lotka–Volterra rates in a JSON file:

    lifeos stability --parameters parameters.json --output artifacts/stability.json

The report computes the coexistence equilibrium and Jacobian eigenvalues. The ideal model has a neutrally stable linear center, not an asymptotically stable attractor. This local analysis is not a field-ecology conclusion.

## Bifurcation and chaos diagnostics (v1.2 research extension)

Sweep the discrete logistic-map parameter and record post-transient orbit samples and finite-time Lyapunov estimates:

    lifeos bifurcation --r-values 2.8,3.2,3.5,3.7,3.9,4.0 --iterations 1200 --transient 800 --output artifacts/bifurcation.json
    lifeos lyapunov --r 4.0 --iterations 5000 --transient 1000 --output artifacts/lyapunov.json

A positive finite-time Lyapunov estimate is a chaos candidate indicator, not proof of chaos. Results depend on initial conditions, transient selection, finite precision and sampling; the logistic map is a mathematical benchmark, not a real-world model validation.

## Numerical solver laboratory

The Python API provides fixed-step Euler and classical RK4 integration for finite-dimensional ODEs:

    from lifeos.numerical import integrate_ode
    result = integrate_ode(lambda t, y: -y, [1.0], (0.0, 1.0), 0.01, method="rk4")

`compare_ode_solvers` compares both methods on a shared grid. Solver disagreement is not a calibrated error estimate; validate with analytic solutions or step refinement.

## Bounded benchmark hyperparameter search

Create a JSON file with `base_config` and `search_space`, for example:

    {"base_config":{"system":"logistic","trajectories":8,"steps":300,"seed":7},"search_space":{"degree":[1,2,3],"threshold":[0.01,0.05,0.1]}}

Run `lifeos optimize --input search.json --max-trials 64 --output artifacts/search.json`. The bounded Cartesian search selects the lowest mean held-out vector-field RMSE. Since the benchmark holdout is reused for selection, the winning score is optimistic; use a separate untouched test set for final evaluation.

## Benchmark ablation analysis

Create a JSON specification containing a `base_config` and named `ablations`, each with explicit parameter overrides. Example: `{"base_config":{"system":"logistic","trajectories":8,"steps":300,"seed":7},"ablations":[{"name":"without-smoothing","overrides":{"derivative_method":"gradient"}},{"name":"degree-one","overrides":{"degree":1}}]}`. Run `lifeos ablate --input ablations.json --output artifacts/ablation.json`. The report includes baseline and per-variant RMSE, per-target metrics, and deltas. This is a diagnostic comparison on reused synthetic benchmark holdouts, not causal feature attribution.

## Cite this software

If you use SAYANOX LIFEOS in research, consult the archived software citation [DOI 10.5281/zenodo.25472041](https://doi.org/10.5281/zenodo.25472041). Citation metadata is provided in [CITATION.cff](CITATION.cff); see the [citation and reproducibility guide](docs/CITATION.md). Cite the precise archived version actually used.

## License

Apache-2.0. See [LICENSE](LICENSE).
