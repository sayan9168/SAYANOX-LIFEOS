# LIFEOS research protocols

## LIFEOS-R002: trajectory-holdout equation-discovery benchmark

Training and test data are separated by whole trajectory IDs. Fit sparse polynomial models using noisy training trajectories and derivative estimates. Score predictions on analytic vector fields evaluated at clean held-out states. Never split adjacent points from one trajectory across training and test sets.

## LIFEOS-R003: local-polynomial derivative estimator

At each time point, select an odd-sized local window. Center timestamps at the evaluation time and scale by the maximum absolute offset. Fit a polynomial by least squares and use its linear coefficient divided by the time scale as the derivative estimate. This is a smoothing estimator, not a universal denoiser. Report window sensitivity.

## LIFEOS-R004: multi-system benchmark

- Lotka–Volterra: dx/dt = 1.1x - 0.4xy; dy/dt = 0.1xy - 0.4y.
- Logistic growth: dx/dt = 0.8x(1 - x/10).
- Lorenz: dx/dt = 10(y-x); dy/dt = x(28-z)-y; dz/dt = xy-(8/3)z.

All are fixed-step RK4 synthetic benchmarks with known vector fields, not evidence of new scientific discoveries.

## LIFEOS-R005: repeated-seed robustness

1. Predeclare at least two unique integer seeds.
2. Run the same benchmark configuration independently for every seed.
3. Preserve individual target-level RMSE.
4. Report mean, sample standard deviation, median and empirical 2.5%/97.5% quantiles.
5. Treat these as empirical run-to-run variation, not calibrated confidence intervals.

## LIFEOS-R006: noise and threshold sensitivity

1. Predeclare finite, non-negative noise levels and sparse-fit thresholds.
2. Evaluate their Cartesian product using the same declared seed.
3. Record settings, trajectory split IDs and target metrics for every cell.
4. Treat the grid as deterministic sensitivity analysis, not probabilistic uncertainty.
5. Do not select settings on a holdout and reuse that holdout as an unbiased final estimate.

## LIFEOS-R007: sparse model comparison

1. Declare polynomial degree and candidate sparsity thresholds before fitting.
2. Fit each candidate to the same supplied observations.
3. Record active terms, in-sample RMSE, R², AIC and BIC.
4. Select the lowest-BIC candidate, using AIC as a tie-breaker.
5. Treat AIC/BIC as fitting-data diagnostics; use independent holdout or nested validation for predictive performance.

## LIFEOS-R008: equation support recovery

1. Use only when ground-truth equations are independently known.
2. Define active-term tolerance before scoring.
3. Compare discovered and true supports using precision, recall, F1, false positives and false negatives.
4. Report coefficient RMSE over the union of active supports.
5. Do not interpret synthetic support recovery as evidence of real-world discovery.

## LIFEOS-R009: blocked cross-validation and residual diagnostics

1. Predeclare the number of contiguous folds, polynomial degree and sparsity threshold.
2. Hold out each contiguous block in turn and train on all remaining observations.
3. Report per-fold RMSE, training-mean baseline RMSE, test R² and active-term count.
4. Preserve out-of-fold residuals in observation order and report shape, spread and lag-1 dependence diagnostics.
5. Use seeded residual bootstrap only as a resampling summary for the residual mean; do not call it a prediction interval.
6. Blocked K-fold can train on observations later than a held-out block. Use a predeclared forward-time holdout for forecasting claims.
7. Use nested validation or a separate untouched test set when tuning thresholds or model families.

## Threats to validity

- Polynomial features may contain the known ground-truth terms.
- The systems are idealized synthetic benchmarks, not field observations.
- Lorenz dynamics are sensitive to initial conditions and numerical integration.
- Low test error does not establish causality, novelty or real-world validity.
- Repeated-seed quantiles are not calibrated confidence intervals.
- AIC/BIC on fitting data do not replace independent predictive validation.
- Temporal dependence can make blocked-fold metrics optimistic.
