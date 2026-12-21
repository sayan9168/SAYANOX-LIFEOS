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
Save reports as JSON objects, optionally fingerprint datasets with SHA-256, derive deterministic IDs from report/configuration hashes, and preserve source artifacts. Serialize concurrent updates because the registry is a local single-writer JSON file.

## LIFEOS-R011: dataset quality assessment
Validate headered numeric CSV, reject malformed/non-finite cells, report column statistics and duplicate rows, and inspect monotonicity and uniform sampling for time columns. Interpret warnings using domain knowledge.

## LIFEOS-R012: HTML research report export
Accept a JSON object, escape report-derived strings before embedding, and preserve JSON as the machine-readable source of record.

## LIFEOS-R013: forward-chaining validation
1. Preserve original observation order.
2. Reserve an initial contiguous training prefix.
3. Split remaining observations into consecutive test blocks.
4. For each block, fit only on rows strictly before that block.
5. Compare against a training-mean baseline.
6. Report fold-level RMSE, baseline RMSE and test R² where defined.
7. Keep a final untouched test period for confirmatory claims.

## LIFEOS-R014: registry integrity audit
1. Recompute SHA-256 for available report and dataset artifacts.
2. Classify artifacts as match, mismatch, not recorded or unverifiable.
3. Treat any mismatch as an integrity failure.
4. Treat missing paths as unverifiable, not successful verification.
5. Matching hashes are byte-integrity evidence only.

## Threats to validity
- Polynomial feature libraries may contain known ground-truth terms.
- Synthetic systems do not validate field observations.
- Lorenz trajectories are sensitive to initial conditions and numerical integration.
- Temporal dependence can make blocked-fold metrics optimistic.
- Forward-chaining does not solve distribution shift or tuning leakage.
- AIC/BIC do not replace held-out evaluation.
- Provenance fingerprints do not prove scientific validity.
