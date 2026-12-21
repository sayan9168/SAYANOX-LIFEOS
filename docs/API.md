# SAYANOX LIFEOS API Reference

Version 1.0.0. This reference documents the public research-preview API.

## Data and simulation

- lifeos.data.load_numeric_csv(path): load a headered numeric CSV as NumPy arrays; rejects duplicate headers, empty input, non-numeric cells and non-finite values.
- lifeos.simulation.lotka_volterra(steps, dt): deterministic Lotka–Volterra synthetic data.
- lifeos.systems.simulate_system(name, steps, dt, initial=None): simulate a supported system with fixed-step RK4.
- lifeos.systems.vector_field(name, state): evaluate the configured analytic vector field.

## Discovery and validation

- lifeos.discovery.polynomial_library(data, degree=2): construct polynomial features and names.
- lifeos.discovery.sparse_fit(data, target, degree=2, threshold=0.05, iterations=10): exploratory sequential-thresholded least squares; not causal identification.
- lifeos.validation.compare_sparse_models(data, target, thresholds, degree=2): compare in-sample sparse fits using AIC/BIC.
- lifeos.diagnostics.blocked_cross_validation(data, target, n_splits=5, degree=2, threshold=0.05): contiguous blocked K-fold; training may include later observations.
- lifeos.forecast.forward_chaining_validation(data, target, n_splits=5, degree=2, threshold=0.05): expanding-window evaluation; training rows strictly precede each test block.
- lifeos.diagnostics.residual_diagnostics(residuals, n_bootstrap=1000, seed=7): descriptive residual statistics and bootstrap interval for the residual mean.

## Reproducibility and reporting

- lifeos.experiments.sha256_file(path): streaming SHA-256 digest.
- lifeos.experiments.register_experiment(report_path, registry_path, name, dataset_path=None, metadata=None): register report and optional dataset hashes.
- lifeos.experiments.list_experiments(registry_path): read registry records.
- lifeos.audit.audit_registry(registry_path): compare stored hashes with files currently available at stored paths.
- lifeos.reporting.assess_dataset(path): structural numeric CSV assessment.
- lifeos.reporting.export_html_report(report_path, output_path): export escaped, self-contained HTML.

## CLI examples

    lifeos forecast-validate --input observations.csv --target prey --folds 5 --output artifacts/forward.json
    lifeos register --report artifacts/forward.json --name forward-baseline --dataset observations.csv
    lifeos audit-registry --registry experiments/registry.json --output artifacts/integrity.json
    lifeos report --input artifacts/forward.json --output artifacts/forward.html

## Reproducibility and research status

Store raw inputs, package version, CLI arguments, Python/NumPy versions and reports. Floating-point results may vary across platforms and numerical-library versions. LIFEOS 1.0.0 is a research preview; it is not peer-reviewed, does not establish causality, and does not certify data authenticity or scientific validity.
