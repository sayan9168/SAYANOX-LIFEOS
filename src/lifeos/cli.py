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
from lifeos.simulation import lotka_volterra
from lifeos.systems import SYSTEMS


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
    bench = sub.add_parser("benchmark", help="evaluate on held-out simulated trajectories")
    bench.add_argument("--system", choices=SYSTEMS, default="lotka_volterra")
    bench.add_argument("--trajectories", type=int, default=8)
    bench.add_argument("--steps", type=int, default=400)
    bench.add_argument("--dt", type=float, default=0.02)
    bench.add_argument("--noise-std", type=float, default=0.02)
    bench.add_argument("--train-fraction", type=float, default=0.75)
    bench.add_argument("--seed", type=int, default=7)
    bench.add_argument("--degree", type=int, default=2)
    bench.add_argument("--threshold", type=float, default=0.05)
    bench.add_argument("--derivative-method", choices=["local_polynomial", "gradient"],
                       default="local_polynomial")
    bench.add_argument("--derivative-window", type=int, default=9)
    bench.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.command == "simulate":
        result = lotka_volterra(args.steps, args.dt)
        with args.output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(result.keys())
            writer.writerows(zip(*result.values()))
        print(f"Wrote {args.steps} synthetic samples to {args.output}")
        return
    if args.command == "benchmark":
        report = run_benchmark(
            system=args.system, trajectories=args.trajectories, steps=args.steps, dt=args.dt,
            noise_std=args.noise_std, train_fraction=args.train_fraction, seed=args.seed,
            degree=args.degree, threshold=args.threshold,
            derivative_method=args.derivative_method, derivative_window=args.derivative_window,
        )
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {args.system} held-out benchmark to {args.output}")
        return
    columns = load_numeric_csv(args.input)
    if not {"time", "prey", "predator"}.issubset(columns):
        raise SystemExit("input must contain time, prey, and predator columns")
    gaps = np.diff(columns["time"])
    if gaps.size == 0 or np.any(gaps <= 0) or not np.allclose(gaps, gaps[0]):
        raise SystemExit("discovery requires uniformly sampled, increasing time values")
    state = np.column_stack((columns["prey"], columns["predator"]))
    derivative = np.gradient(columns[args.target], columns["time"])
    report = sparse_fit(state, derivative, args.degree, args.threshold)
    report.update({"target": args.target, "input": str(args.input),
                   "derivative_method": "numpy.gradient",
                   "limitation": "Regression is exploratory and not causal identification."})
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote exploratory report to {args.output}")


if __name__ == "__main__":
    main()
