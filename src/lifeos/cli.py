"""LIFEOS command-line interface."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from lifeos.benchmark import run_benchmark
from lifeos.data import load_numeric_csv
from lifeos.discovery import sparse_fit
from lifeos.experiments import list_experiments, register_experiment
from lifeos.forecast import forward_chaining_validation
from lifeos.audit import audit_registry
from lifeos.uncertainty import split_conformal_interval
from lifeos.reporting import assess_dataset, export_html_report
from lifeos.robustness import run_repeated_benchmarks, run_sensitivity_sweep
from lifeos.simulation import lotka_volterra
from lifeos.systems import SYSTEMS
from lifeos.validation import compare_sparse_models
from lifeos.competition import compete_models
from lifeos.parameters import estimate_lotka_volterra_parameters
from lifeos.stability import analyze_lotka_volterra_stability
from lifeos.bifurcation import logistic_map_bifurcation, estimate_logistic_map_lyapunov
from lifeos.orchestration import run_experiment_plan
from lifeos.optimization import optimize_benchmark
from lifeos.ablation import run_benchmark_ablation
from lifeos.research import (compare_experiments, export_bundle, propose_hypothesis,
                             symbolic_regression)


def _common_benchmark_options(command):
    command.add_argument("--system", choices=SYSTEMS, default="lotka_volterra")
    command.add_argument("--trajectories", type=int, default=8)
    command.add_argument("--steps", type=int, default=400)
    command.add_argument("--dt", type=float, default=0.02)
    command.add_argument("--train-fraction", type=float, default=0.75)
    command.add_argument("--degree", type=int, default=2)
    command.add_argument("--derivative-method", choices=["local_polynomial", "gradient"], default="local_polynomial")
    command.add_argument("--derivative-window", type=int, default=9)
    command.add_argument("--output", type=Path, required=True)


def _load_discovery_data(path, target_name):
    columns = load_numeric_csv(path)
    if not {"time", "prey", "predator"}.issubset(columns):
        raise SystemExit("input must contain time, prey, and predator columns")
    gaps = np.diff(columns["time"])
    if gaps.size == 0 or np.any(gaps <= 0) or not np.allclose(gaps, gaps[0]):
        raise SystemExit("discovery requires uniformly sampled, increasing time values")
    return np.column_stack((columns["prey"], columns["predator"])), np.gradient(columns[target_name], columns["time"])


def main():
    parser = argparse.ArgumentParser(prog="lifeos", description="SAYANOX LIFEOS research toolkit")
    sub = parser.add_subparsers(dest="command", required=True)
    sim = sub.add_parser("simulate", help="generate synthetic Lotka–Volterra data")
    sim.add_argument("--steps", type=int, default=500)
    sim.add_argument("--dt", type=float, default=0.02)
    sim.add_argument("--output", type=Path, required=True)
    fit = sub.add_parser("discover", help="fit an exploratory sparse polynomial model")
    fit.add_argument("--input", type=Path, required=True)
    fit.add_argument("--target", choices=["prey", "predator"], required=True)
    fit.add_argument("--degree", type=int, default=2)
    fit.add_argument("--threshold", type=float, default=0.05)
    fit.add_argument("--output", type=Path, required=True)
    select = sub.add_parser("model-select", help="compare sparse models using AIC/BIC")
    select.add_argument("--input", type=Path, required=True)
    select.add_argument("--target", choices=["prey", "predator"], required=True)
    select.add_argument("--degree", type=int, default=2)
    select.add_argument("--thresholds", default="0.001,0.01,0.05,0.1")
    select.add_argument("--output", type=Path, required=True)
    bench = sub.add_parser("benchmark", help="evaluate on held-out simulated trajectories")
    _common_benchmark_options(bench)
    bench.add_argument("--noise-std", type=float, default=0.02)
    bench.add_argument("--seed", type=int, default=7)
    bench.add_argument("--threshold", type=float, default=0.05)
    robust = sub.add_parser("robustness", help="repeat a benchmark across random seeds")
    _common_benchmark_options(robust)
    robust.add_argument("--noise-std", type=float, default=0.02)
    robust.add_argument("--threshold", type=float, default=0.05)
    robust.add_argument("--seeds", default="7,17,27,37,47")
    sensitivity = sub.add_parser("sensitivity", help="sweep noise and sparse-fit thresholds")
    _common_benchmark_options(sensitivity)
    sensitivity.add_argument("--seed", type=int, default=7)
    sensitivity.add_argument("--noise-levels", default="0,0.01,0.02,0.05")
    sensitivity.add_argument("--thresholds", default="0.01,0.05,0.1")
    validate = sub.add_parser("validate", help="run blocked cross-validation and residual diagnostics")
    validate.add_argument("--input", type=Path, required=True)
    validate.add_argument("--target", choices=["prey", "predator"], required=True)
    validate.add_argument("--degree", type=int, default=2)
    validate.add_argument("--threshold", type=float, default=0.05)
    validate.add_argument("--folds", type=int, default=5)
    validate.add_argument("--bootstrap", type=int, default=1000)
    validate.add_argument("--seed", type=int, default=7)
    validate.add_argument("--output", type=Path, required=True)
    forward = sub.add_parser("forecast-validate", help="run expanding-window forward validation")
    forward.add_argument("--input", type=Path, required=True)
    forward.add_argument("--target", choices=["prey", "predator"], required=True)
    forward.add_argument("--degree", type=int, default=2)
    forward.add_argument("--threshold", type=float, default=0.05)
    forward.add_argument("--folds", type=int, default=5)
    forward.add_argument("--output", type=Path, required=True)
    interval = sub.add_parser("interval", help="build split-conformal intervals from calibration residuals")
    interval.add_argument("--calibration-report", type=Path, required=True)
    interval.add_argument("--predictions", required=True, help="comma-separated point predictions")
    interval.add_argument("--alpha", type=float, default=0.1)
    interval.add_argument("--output", type=Path, required=True)
    audit = sub.add_parser("audit-registry", help="verify registered report and dataset hashes")
    audit.add_argument("--registry", type=Path, default=Path("experiments/registry.json"))
    audit.add_argument("--output", type=Path, required=True)
    register = sub.add_parser("register", help="register a JSON report with provenance hashes")
    register.add_argument("--report", type=Path, required=True)
    register.add_argument("--name", required=True)
    register.add_argument("--dataset", type=Path)
    register.add_argument("--registry", type=Path, default=Path("experiments/registry.json"))
    register.add_argument("--metadata", default="{}")
    listing = sub.add_parser("experiments", help="list locally registered experiments")
    listing.add_argument("--registry", type=Path, default=Path("experiments/registry.json"))
    assess = sub.add_parser("assess", help="audit numeric CSV dataset quality")
    assess.add_argument("--input", type=Path, required=True)
    assess.add_argument("--output", type=Path, required=True)
    render = sub.add_parser("report", help="export a JSON report as standalone HTML")
    render.add_argument("--input", type=Path, required=True)
    render.add_argument("--output", type=Path, required=True)
    competition = sub.add_parser("compete", help="compare candidate sparse models on one holdout")
    competition.add_argument("--input", type=Path, required=True)
    competition.add_argument("--target", choices=["prey", "predator"], required=True)
    competition.add_argument("--candidates", default="1:0,2:0.01,2:0.05", help="comma-separated degree:threshold pairs")
    competition.add_argument("--test-fraction", type=float, default=0.2)
    competition.add_argument("--seed", type=int, default=7)
    competition.add_argument("--output", type=Path, required=True)
    hypothesis = sub.add_parser("hypothesis", help="propose a tentative falsifiable hypothesis")
    hypothesis.add_argument("--input", type=Path, required=True)
    hypothesis.add_argument("--target", choices=["prey", "predator"], required=True)
    hypothesis.add_argument("--degree", type=int, default=2)
    hypothesis.add_argument("--threshold", type=float, default=0.05)
    hypothesis.add_argument("--output", type=Path, required=True)
    symbolic = sub.add_parser("symbolic", help="run bounded symbolic expression search")
    symbolic.add_argument("--input", type=Path, required=True)
    symbolic.add_argument("--target", choices=["prey", "predator"], required=True)
    symbolic.add_argument("--max-depth", type=int, default=2)
    symbolic.add_argument("--seed", type=int, default=7)
    symbolic.add_argument("--output", type=Path, required=True)
    compare = sub.add_parser("compare-reports", help="compare two JSON experiment reports")
    compare.add_argument("--first", type=Path, required=True)
    compare.add_argument("--second", type=Path, required=True)
    compare.add_argument("--output", type=Path, required=True)
    bundle = sub.add_parser("bundle", help="create deterministic reproducibility ZIP bundle")
    bundle.add_argument("--report", type=Path, required=True)
    bundle.add_argument("--configuration", type=Path, required=True)
    bundle.add_argument("--output", type=Path, required=True)
    verify = sub.add_parser("validate-bundle", help="validate bundle members and hashes")
    verify.add_argument("--input", type=Path, required=True)
    verify.add_argument("--output", type=Path, required=True)
    estimate = sub.add_parser("estimate-parameters", help="estimate Lotka-Volterra rates from observed prey/predator data")
    estimate.add_argument("--input", type=Path, required=True)
    estimate.add_argument("--output", type=Path, required=True)
    stability = sub.add_parser("stability", help="analyze local stability of the Lotka-Volterra coexistence equilibrium")
    stability.add_argument("--parameters", type=Path, required=True, help="JSON object containing alpha, beta, gamma, delta")
    stability.add_argument("--output", type=Path, required=True)
    bifurcation = sub.add_parser("bifurcation", help="sweep logistic-map parameter values and estimate Lyapunov exponents")
    bifurcation.add_argument("--r-values", default="2.8,3.2,3.5,3.7,3.9,4.0")
    bifurcation.add_argument("--x0", type=float, default=0.213)
    bifurcation.add_argument("--iterations", type=int, default=1200)
    bifurcation.add_argument("--transient", type=int, default=800)
    bifurcation.add_argument("--samples", type=int, default=80)
    bifurcation.add_argument("--output", type=Path, required=True)
    lyapunov = sub.add_parser("lyapunov", help="estimate logistic-map finite-time Lyapunov exponent")
    lyapunov.add_argument("--r", type=float, required=True)
    lyapunov.add_argument("--x0", type=float, default=0.213)
    lyapunov.add_argument("--iterations", type=int, default=5000)
    lyapunov.add_argument("--transient", type=int, default=1000)
    lyapunov.add_argument("--output", type=Path, required=True)
    optimize = sub.add_parser("optimize", help="search a bounded benchmark hyperparameter grid")
    optimize.add_argument("--input", type=Path, required=True)
    optimize.add_argument("--max-trials", type=int, default=64)
    optimize.add_argument("--output", type=Path, required=True)
    ablate = sub.add_parser("ablate", help="run one-factor-at-a-time benchmark ablation analysis")
    ablate.add_argument("--input", type=Path, required=True, help="JSON with base_config and ablations")
    ablate.add_argument("--output", type=Path, required=True)
    plan = sub.add_parser("run-plan", help="run a local sequential experiment plan from JSON")
    plan.add_argument("--input", type=Path, required=True, help="JSON array of experiments")
    plan.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    if args.command == "ablate":
        specification = json.loads(args.input.read_text(encoding="utf-8"))
        report = run_benchmark_ablation(specification["base_config"], specification["ablations"])
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
        print(f"Wrote ablation report to {args.output}")
        return
    if args.command == "optimize":
        specification = json.loads(args.input.read_text(encoding="utf-8"))
        report = optimize_benchmark(specification["base_config"], specification["search_space"], max_trials=args.max_trials)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote optimization report to {args.output}")
        return
    if args.command == "run-plan":
        plan_data = json.loads(args.input.read_text(encoding="utf-8"))
        def benchmark_runner(config):
            return run_benchmark(**config)
        report = run_experiment_plan(plan_data, {"benchmark": benchmark_runner})
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
        print(f"Wrote experiment plan report to {args.output}")
        if report["status"] == "failed":
            raise SystemExit("one or more experiments failed; see report")
        return
    if args.command == "bifurcation":
        try:
            rates = [float(value.strip()) for value in args.r_values.split(",") if value.strip()]
        except ValueError as exc:
            raise SystemExit("--r-values must be comma-separated numbers") from exc
        report = logistic_map_bifurcation(rates, x0=args.x0, iterations=args.iterations,
            transient=args.transient, samples_per_parameter=args.samples)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
        print(f"Wrote bifurcation report to {args.output}")
        return
    if args.command == "lyapunov":
        report = estimate_logistic_map_lyapunov(args.r, x0=args.x0,
            iterations=args.iterations, transient=args.transient)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
        print(f"Wrote Lyapunov report to {args.output}")
        return
    if args.command == "stability":
        report = analyze_lotka_volterra_stability(json.loads(args.parameters.read_text(encoding="utf-8")))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
        print(f"Wrote stability report to {args.output}")
        return
    if args.command == "estimate-parameters":
        columns = load_numeric_csv(args.input)
        if not {"time", "prey", "predator"}.issubset(columns):
            raise SystemExit("input must contain time, prey, and predator columns")
        state = np.column_stack((columns["prey"], columns["predator"]))
        report = estimate_lotka_volterra_parameters(state, columns["time"])
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\\n", encoding="utf-8")
        print(f"Wrote parameter estimation report to {args.output}")
        return
    if args.command in {"compare-reports", "bundle", "validate-bundle"}:
        if args.command == "compare-reports":
            result = compare_experiments(json.loads(args.first.read_text()), json.loads(args.second.read_text()))
        elif args.command == "bundle":
            result = export_bundle(json.loads(args.report.read_text()), json.loads(args.configuration.read_text()), args.output)
            print(f"Wrote reproducibility bundle to {args.output}")
            return
        else:
            from lifeos.research import validate_bundle
            result = validate_bundle(args.input)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {args.command} result to {args.output}")
        return
    if args.command == "experiments":
        print(json.dumps(list_experiments(args.registry), indent=2))
        return
    if args.command == "register":
        try:
            metadata = json.loads(args.metadata)
        except json.JSONDecodeError as exc:
            raise SystemExit(f"invalid --metadata JSON: {exc}") from exc
        result = register_experiment(args.report, args.registry, name=args.name,
                                     dataset_path=args.dataset, metadata=metadata)
        print(json.dumps(result, indent=2))
        return
    if args.command == "audit-registry":
        result = audit_registry(args.registry)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote registry audit to {args.output}")
        return
    if args.command == "interval":
        calibration = json.loads(args.calibration_report.read_text(encoding="utf-8"))
        residuals = calibration.get("out_of_fold_residuals", calibration.get("residuals"))
        if residuals is None:
            raise SystemExit("calibration report must contain out_of_fold_residuals or residuals")
        predictions = [float(value.strip()) for value in args.predictions.split(",") if value.strip()]
        result = split_conformal_interval(predictions, residuals, alpha=args.alpha)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote conformal interval report to {args.output}")
        return
    if args.command == "report":
        export_html_report(args.input, args.output)
        print(f"Wrote HTML research report to {args.output}")
        return
    if args.command == "assess":
        result = assess_dataset(args.input)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote dataset quality report to {args.output}")
        return

    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.command == "simulate":
        result = lotka_volterra(args.steps, args.dt)
        with args.output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(result.keys())
            writer.writerows(zip(*result.values()))
        print(f"Wrote {args.steps} synthetic samples to {args.output}")
        return
    if args.command in {"compete", "symbolic", "hypothesis"}:
        state, target = _load_discovery_data(args.input, args.target)
        if args.command == "hypothesis":
            fitted = sparse_fit(state, target, args.degree, args.threshold)
            report = propose_hypothesis(state, target, fitted)
        elif args.command == "compete":
            try:
                candidates = tuple((int(item.split(":")[0]), float(item.split(":")[1]))
                                  for item in args.candidates.split(","))
            except (ValueError, IndexError) as exc:
                raise SystemExit("--candidates must be comma-separated degree:threshold pairs") from exc
            report = compete_models(state, target, candidates=candidates,
                                    test_fraction=args.test_fraction, seed=args.seed)
        else:
            report = symbolic_regression(state, target, max_depth=args.max_depth, seed=args.seed)
        report.update({"target": args.target, "input": str(args.input)})
    elif args.command == "forecast-validate":
        state, target = _load_discovery_data(args.input, args.target)
        report = forward_chaining_validation(state, target, n_splits=args.folds,
            degree=args.degree, threshold=args.threshold)
        report.update({"target": args.target, "input": str(args.input)})
    elif args.command == "benchmark":
        report = run_benchmark(system=args.system, trajectories=args.trajectories, steps=args.steps,
            dt=args.dt, noise_std=args.noise_std, train_fraction=args.train_fraction, seed=args.seed,
            degree=args.degree, threshold=args.threshold, derivative_method=args.derivative_method,
            derivative_window=args.derivative_window)
    elif args.command == "robustness":
        seeds = tuple(int(v.strip()) for v in args.seeds.split(",") if v.strip())
        report = run_repeated_benchmarks(seeds=seeds, system=args.system, trajectories=args.trajectories,
            steps=args.steps, dt=args.dt, noise_std=args.noise_std, train_fraction=args.train_fraction,
            degree=args.degree, threshold=args.threshold, derivative_method=args.derivative_method,
            derivative_window=args.derivative_window)
    elif args.command == "sensitivity":
        report = run_sensitivity_sweep(noise_levels=tuple(float(v.strip()) for v in args.noise_levels.split(",")),
            thresholds=tuple(float(v.strip()) for v in args.thresholds.split(",")), seed=args.seed,
            system=args.system, trajectories=args.trajectories, steps=args.steps, dt=args.dt,
            train_fraction=args.train_fraction, degree=args.degree, derivative_method=args.derivative_method,
            derivative_window=args.derivative_window)
    elif args.command == "validate":
        state, target = _load_discovery_data(args.input, args.target)
        from lifeos.diagnostics import blocked_cross_validation, residual_diagnostics
        report = blocked_cross_validation(state, target, n_splits=args.folds,
                                          degree=args.degree, threshold=args.threshold)
        residuals = np.asarray(report.pop("out_of_fold_residuals"), dtype=float)
        report["residual_diagnostics"] = residual_diagnostics(
            residuals, n_bootstrap=args.bootstrap, seed=args.seed)
        report.update({"target": args.target, "input": str(args.input), "seed": args.seed,
                       "bootstrap_resamples": args.bootstrap})
    elif args.command == "model-select":
        state, derivative = _load_discovery_data(args.input, args.target)
        report = compare_sparse_models(state, derivative,
            thresholds=tuple(float(v.strip()) for v in args.thresholds.split(",")), degree=args.degree)
        report.update({"target": args.target, "input": str(args.input)})
    else:
        state, derivative = _load_discovery_data(args.input, args.target)
        report = sparse_fit(state, derivative, args.degree, args.threshold)
        report.update({"target": args.target, "input": str(args.input),
                       "derivative_method": "numpy.gradient",
                       "limitation": "Regression is exploratory and not causal identification."})
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.command} report to {args.output}")


if __name__ == "__main__":
    main()
