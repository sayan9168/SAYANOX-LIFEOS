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

## LIFEOS-R016: reproducibility record
For every reported experiment, preserve enough information for an independent researcher to understand and attempt to reproduce it:
1. Record the LIFEOS version and exact commit or archived DOI version.
2. Record Python, NumPy, and relevant dependency versions.
3. Preserve dataset origin, license, preprocessing steps, and checksums where appropriate.
4. Record model configuration, solver settings, random seeds, and data partitions.
5. Predeclare primary metrics and validation protocol.
6. Preserve machine-readable outputs and document failed or inconclusive runs.
7. Keep confirmatory data separate from model selection and calibration data.

## Threats to validity

- Polynomial feature libraries may contain known ground-truth terms.
- Synthetic systems do not validate field observations.
- Lorenz trajectories are sensitive to initial conditions and numerical integration.
- Temporal dependence can make blocked-fold metrics optimistic.
- AIC/BIC do not replace held-out evaluation.
- Conformal coverage assumptions can fail under serial dependence or distribution shift.
- Provenance fingerprints do not prove data authenticity or scientific validity.

## Software citation

The archived software record is identified by [DOI 10.5281/zenodo.25472041](https://doi.org/10.5281/zenodo.25472041). Consult [CITATION.md](CITATION.md) for citation and reproducibility instructions.
