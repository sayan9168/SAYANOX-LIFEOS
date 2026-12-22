# Python API

All core features use NumPy and run locally; arrays should be finite float data.

## Existing API

- `lifeos.discovery.polynomial_library(data, degree=2)` creates intercept and complete polynomial monomials through degree 5.
- `lifeos.discovery.sparse_fit(data, target, degree=2, threshold=0.05, feature_functions=None)` fits sequential thresholded least squares. Optional custom pure callables return one finite value per row and extend the library; output includes design rank and condition number. Coefficient thresholding is scale-dependent; inspect conditioning and validate out of sample.
- `lifeos.validation.compare_sparse_models(...)` compares thresholds in-sample using AIC/BIC. It is model-selection support, not holdout performance.
- `lifeos.forecast.forward_chaining_validation(...)` enforces expanding temporal folds.

## Research API (v1.1)

- `dataset_fingerprint(data, target) -> str`: SHA-256 of canonical float64 values and shapes.
- `propose_hypothesis(data, target, fitted) -> dict`: creates a tentative hypothesis with assumptions, evidence, and falsification criteria. Not a scientific conclusion.
- `symbolic_regression(data, target, max_features=8, max_depth=2, seed=0) -> dict`: bounded fixed grammar search; reports held-out RMSE and complexity. The held-out partition is seeded; do not repeatedly tune on it.
- `bootstrap_mean_interval(values, confidence=.95, n_bootstrap=2000, seed=0) -> dict`: percentile bootstrap for independent sampling units; reports n, interval and standardized mean effect size.
- `compare_experiments(first, second) -> dict`: metric differences and configuration deltas; no significance claims.
- `compete_models(data, target, candidates, test_fraction=.2, seed=0) -> dict`: fits candidate sparse polynomial models on identical training indices and reports held-out RMSE, MAE, R², AIC/BIC, complexity and dataset fingerprint. The split is row-wise random; use only for independent exchangeable rows, not forecasting. Selecting on this holdout biases the winner's score.
- `paired_permutation_test(first, second, n_permutations=10000, seed=0) -> dict`: two-sided paired sign-flip Monte Carlo test, only valid for independent paired units with exchangeable signs under the null. Reports effect size and sample count; insufficient samples are errors.
- `export_bundle(report, configuration, output)` and `validate_bundle(path)`: deterministic ZIP and hash validation. Hash agreement detects byte consistency only, not authenticity.

- `lifeos.parameters.estimate_lotka_volterra_parameters(state, time) -> dict`: estimates four Lotka–Volterra rates using finite-difference derivatives and linear least squares; reports rank, conditioning and residual metrics. Estimates are sensitive to noise and model misspecification.

`lifeos.stability.analyze_lotka_volterra_stability(parameters) -> dict`: computes the positive-rate coexistence equilibrium, Jacobian, eigenvalues and local linear classification. The ideal model gives a neutral center, not asymptotic stability.

- `lifeos.bifurcation.logistic_map_bifurcation(r_values, ...) -> dict`: computes post-transient logistic-map orbit samples and finite-time Lyapunov estimates over a parameter sweep.
- `lifeos.bifurcation.estimate_logistic_map_lyapunov(r, ...) -> dict`: estimates the orbit-averaged finite-time Lyapunov exponent for one logistic-map parameter. Positive estimates are candidate indicators only, not proof of chaos.

- `lifeos.numerical.integrate_ode(rhs, initial_state, t_span, step_size, method='rk4') -> dict`: fixed-step Euler or classical RK4 integration with strict state/RHS validation and endpoint handling.
- `lifeos.numerical.compare_ode_solvers(...) -> dict`: compares Euler and RK4 trajectories on the same grid. Solver disagreement is not a calibrated error estimate.

No API implements causal discovery, general PDE discovery, physics-law discovery, or universal symbolic regression.


## Benchmark optimization

`lifeos.optimization.optimize_benchmark(base_config, search_space, max_trials=64)` performs bounded Cartesian search over allowlisted benchmark parameters. It selects by mean held-out vector-field RMSE; because the benchmark holdout is reused, final evaluation requires a separate untouched test set.


- `lifeos.ablation.run_benchmark_ablation(base_config, ablations) -> dict`: one-factor-at-a-time named override comparisons against a baseline benchmark, with aggregate/per-target RMSE deltas. Uses the same benchmark protocol and seed; not causal attribution or independent confirmation.
