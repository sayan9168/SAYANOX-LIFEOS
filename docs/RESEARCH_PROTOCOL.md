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
Save reports as JSON objects, optionally fingerprint datasets with SHA-256, derive deterministic IDs from report/configuration hashes, and preserve source artifacts. Serialize concurrent updates because the registry is a local single-writer JSON file. Hashes do not establish authenticity or scientific validity.

## LIFEOS-R011: dataset quality assessment
1. Validate that the input is a headered numeric CSV.
2. Reject malformed, non-numeric and non-finite values.
3. Report row/column counts, ranges, means, spread and unique counts.
4. Flag constant columns and duplicate complete rows.
5. If a time column exists, report strict ordering and uniform spacing.
6. Interpret warnings using domain knowledge; this is not a universal quality score.

## LIFEOS-R012: HTML research report export
1. Accept a JSON object report.
2. Escape all report-derived strings before embedding in HTML.
3. Preserve the original JSON as the machine-readable source of record.
4. Treat HTML as a presentation artifact, not an independent validation result.

## LIFEOS-R013: expanding-window forward validation
1. Preserve observation order and reserve an initial training prefix.
2. Partition later observations into contiguous test blocks.
3. For each block, fit only on rows strictly earlier than its first test row.
4. Report fold RMSE, training-mean baseline RMSE, test R² and active terms.
5. Keep an untouched final period for confirmatory evaluation.
6. This protocol does not eliminate temporal dependence or tuning leakage.

## LIFEOS-R014: split-conformal residual intervals
1. Obtain calibration residuals from data not used to fit the final predictor.
2. Use absolute residuals and the finite-sample order statistic at rank ceil((n+1)(1-alpha)).
3. Construct symmetric intervals around supplied point predictions.
4. Nominal coverage assumes exchangeability; serial dependence and distribution shift can invalidate it.
5. Never describe these intervals as guaranteed time-series coverage.

## LIFEOS-R015: registry integrity audit
Recompute SHA-256 for each registered report and optional dataset. Classify each artifact as match, mismatch, not recorded or unverifiable. Hash agreement establishes byte equality only, not source authenticity or scientific validity.

## LIFEOS-R016: model competition on a common holdout
1. Predeclare candidates, split fraction and seed.
2. Create a single seeded row split before fitting; use identical train and test indices for every candidate.
3. Fit transformations and coefficients using training rows only. Current competition fits raw polynomial features; it learns no held-out normalization.
4. Report held-out RMSE, MAE and R², plus AIC/BIC calculated from held-out residual likelihood and the active parameter count. These test-set AIC/BIC are descriptive comparisons, not classical training-likelihood criteria.
5. Selection by holdout makes the winning score optimistic. Use nested validation or a final untouched dataset for confirmatory estimation.

## LIFEOS-R017: paired sign-flip test and bootstrap
1. Pass paired scores indexed by independent sampling units, not individual dependent time samples.
2. Sign-flip permutation tests a zero-centered paired difference under exchangeable signs; report the two-sided Monte Carlo p-value, number of pairs, effect size and seed.
3. A percentile bootstrap interval for a mean assumes the supplied observations represent independent sampling units. Block or cluster resampling is needed when the sampling design is dependent.
4. Invalid or fewer-than-two paired observations are errors; no significance claim is made without a valid test.

## LIFEOS-R018: bounded symbolic and hypothesis proposals
1. Restrict symbolic search to documented fixed arithmetic and elementary-function grammar and explicit depth/feature bounds.
2. Use seeded held-out rows; do not iteratively tune and reuse that holdout.
3. Report complexity and held-out error. This is a candidate expression, not a recovered law.
4. A generated hypothesis records assumptions, evidence and explicit falsification criteria and is always labeled unvalidated.

## LIFEOS-R019: reproducibility record
For each experiment, record the LIFEOS version and commit or archived DOI version, Python and NumPy versions, dataset origin/license/preprocessing and checksums, model configuration, solver settings, random seeds, data partitions, predeclared metrics, and validation protocol. Preserve machine-readable output and document failed or inconclusive runs. Keep final confirmatory data separate from model selection and calibration data.

## Threats to validity
- Polynomial feature libraries may contain known ground-truth terms.
- Synthetic systems do not validate field observations.
- Lorenz trajectories are sensitive to initial conditions and numerical integration.
- Temporal dependence can make blocked-fold metrics optimistic.
- AIC/BIC do not replace independent predictive validation.
- Provenance fingerprints do not prove authenticity or scientific validity.
- Row-wise random splits are not appropriate for time-ordered or clustered datasets.
