# LIFEOS research protocols

## LIFEOS-R002: trajectory-holdout equation-discovery benchmark
Training and test data are separated by whole trajectory IDs. Fit sparse polynomial models using noisy training trajectories and derivative estimates. Score predictions on analytic vector fields evaluated at clean held-out states.

## LIFEOS-R003: local-polynomial derivative estimator
At each time point, fit a local polynomial on centered and scaled timestamps. The linear coefficient estimates the derivative. Report window sensitivity.

## LIFEOS-R004: multi-system benchmark
- Lotka–Volterra: dx/dt = 1.1x - 0.4xy; dy/dt = 0.1xy - 0.4y.
- Logistic: dx/dt = 0.8x(1 - x/10).
- Lorenz: dx/dt = 10(y-x); dy/dt = x(28-z)-y; dz/dt = xy-(8/3)z.
These are synthetic known systems, not evidence of new discoveries.

## LIFEOS-R005: repeated-seed robustness
Predeclare unique seeds; report per-run metrics, mean, sample standard deviation, median and empirical quantiles. Do not call empirical quantiles calibrated confidence intervals.

## LIFEOS-R006: noise and threshold sensitivity
Predeclare finite non-negative grid values; record each setting and result. Do not tune on a holdout and reuse it for unbiased evaluation.

## LIFEOS-R007: sparse model comparison
Compare candidates fitted to identical observations. Record active terms, RMSE, R², AIC and BIC. Use independent validation for predictive claims.

## LIFEOS-R008: equation support recovery
Only score against independently known ground truth. Predeclare support tolerance and report precision, recall, F1 and coefficient error.

## LIFEOS-R009: blocked cross-validation and residual diagnostics
Use contiguous held-out blocks; report fold metrics and ordered residual diagnostics. This is not forward-chaining forecasting. Bootstrap residual mean intervals are not prediction intervals.

## LIFEOS-R010: experiment provenance registry
1. Save the report as a JSON object.
2. Optionally fingerprint the source dataset using SHA-256.
3. Register a descriptive name and JSON metadata.
4. Derive a deterministic experiment ID from name, report hash, dataset hash and metadata.
5. Preserve the registry JSON and source artifacts with the study.
6. Treat the registry as a local single-writer file; serialize concurrent updates.
7. Hashes detect content changes but do not establish authenticity, correctness or chain of custody.

## Threats to validity
- Polynomial feature libraries may contain known ground-truth terms.
- Synthetic systems do not validate field observations.
- Lorenz trajectories are sensitive to initial conditions and numerical integration.
- Temporal dependence can make blocked-fold metrics optimistic.
- AIC/BIC do not replace held-out evaluation.
- Provenance fingerprints do not prove scientific validity.
