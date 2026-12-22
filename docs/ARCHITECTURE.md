# Architecture and extension boundaries

LIFEOS is a Python 3.11+, NumPy-first package with a local/offline core. Current responsibilities are split by module:

- `systems`, `simulation`: deterministic synthetic dynamical systems and RK4.
- `derivatives`, `discovery`: derivative estimation and sparse polynomial regression.
- `benchmark`, `validation`, `forecast`: held-out synthetic evaluation, blocked and expanding-window validation.
- `diagnostics`, `uncertainty`, `robustness`: residual summaries, conformal intervals, repeated-seed/sensitivity summaries.
- `data`, `reporting`: strict numeric CSV ingestion, structural audit and safe HTML presentation.
- `experiments`, `audit`: local provenance registry and integrity checking.
- `research`: dataset fingerprints, hypothesis proposals, bounded symbolic search, resampling summary, report comparison and reproducibility bundles.
- `parameters`: exploratory least-squares estimation of Lotka–Volterra rate parameters with conditioning and residual diagnostics.
- `bifurcation`: logistic-map parameter sweeps, orbit samples and finite-time Lyapunov diagnostics.
- `numerical`: generic fixed-step Euler/RK4 ODE integration and solver comparison diagnostics.
- `optimization`: bounded Cartesian benchmark hyperparameter search with explicit holdout-reuse limitation.
- `ablation`: one-factor-at-a-time benchmark configuration comparisons with baseline-relative metrics.
- `cli`: command parsing and serialization; scientific algorithms remain importable APIs.

Extension interfaces should keep algorithm implementations separate from orchestration and presentation. Future dataset provenance, visualization, orchestration, model-selection and agent adapters should be optional modules, with no cloud/API requirement in the core. The current code does not implement causal discovery, general PDE discovery, physics-law discovery, or scientific-agent integration. Hypotheses and equation candidates are proposals, not facts. Validation design and domain assumptions remain the researcher's responsibility.
