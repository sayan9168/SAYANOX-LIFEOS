# Contributing

Thank you for considering a contribution to SAYANOX LIFEOS.

## Before opening a pull request

- Open an issue describing the research question, proposed method, or defect.
- Keep experiments reproducible; record data provenance, parameters, software versions, and random seeds.
- Add tests for new behavior, numerical edge cases, and scientific assumptions.
- Do not label correlation or regression output as causal evidence.
- Run `pytest` and `ruff check src tests` before submitting a pull request.
- Document assumptions, threats to validity, and limitations alongside methods.
- Preserve backward compatibility unless a change is explicitly documented.

## Research integrity

- Separate training, calibration, validation, and final test data according to the stated protocol.
- Do not tune on a final holdout and then report that same holdout as an unbiased evaluation.
- Report failed, inconclusive, and negative results where relevant.
- Do not claim scientific novelty from synthetic benchmark recovery alone.
- Keep generated reports traceable to their configuration and input data.

## Citation

If your work uses LIFEOS, cite the archived software record using the DOI and metadata in [CITATION.cff](CITATION.cff). See [docs/CITATION.md](docs/CITATION.md) for reproducibility guidance.
