"""Composable, local-first research evaluation utilities.

Generated hypotheses are proposals for testing, never scientific conclusions.
"""
from __future__ import annotations

import hashlib
import json
import math
import zipfile
from pathlib import Path
from typing import Any

import numpy as np


def dataset_fingerprint(data: np.ndarray, target: np.ndarray) -> str:
    """Hash canonical float64 arrays and shapes for a stable dataset identity."""
    x, y = np.asarray(data, dtype=np.float64), np.asarray(target, dtype=np.float64)
    if x.ndim != 2 or y.ndim != 1 or x.shape[0] != y.size or not x.size:
        raise ValueError("data and target must have matching non-empty 2D/1D shapes")
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("dataset values must be finite")
    digest = hashlib.sha256()
    for array in (x, y):
        digest.update(json.dumps(array.shape).encode())
        digest.update(np.ascontiguousarray(array).tobytes())
    return digest.hexdigest()


def propose_hypothesis(data: np.ndarray, target: np.ndarray, fitted: dict[str, Any]) -> dict:
    """Create a falsifiable, explicitly tentative hypothesis from a fitted equation."""
    fingerprint = dataset_fingerprint(data, target)
    terms = fitted.get("terms")
    if not isinstance(terms, list):
        raise TypeError("fitted model must contain a terms list")
    names = [str(term["term"]) for term in terms]
    description = (f"The measured target may be approximated by the fitted terms: {', '.join(names)}."
                   if names else "The measured target may be adequately approximated by a zero-effect model under the selected fit threshold.")
    return {
        "type": "generated_hypothesis", "status": "unvalidated_proposal",
        "hypothesis": description,
        "assumptions": ["observations are representative", "feature specification is adequate",
                        "the fitted relationship is stable in the intended domain"],
        "evidence": {"dataset_sha256": fingerprint, "n_samples": len(target),
                     "in_sample_r2": fitted.get("r2_in_sample"), "terms": terms},
        "falsification_criteria": ["fails on a predeclared independent holdout",
                                    "fails under replication on independently collected data"],
        "caution": "A fitted association is not a causal claim or established scientific fact.",
    }


def bootstrap_mean_interval(values, *, confidence: float = 0.95, n_bootstrap: int = 2000,
                            seed: int = 0) -> dict:
    """Percentile bootstrap interval for the mean of independent sampling units."""
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or x.size < 2 or not np.isfinite(x).all():
        raise ValueError("values must contain at least two finite observations")
    if not 0 < confidence < 1 or n_bootstrap < 100 or seed < 0:
        raise ValueError("confidence must be in (0,1), n_bootstrap >= 100, seed >= 0")
    rng = np.random.default_rng(seed)
    means = np.mean(x[rng.integers(0, x.size, size=(n_bootstrap, x.size))], axis=1)
    tail = (1 - confidence) / 2
    return {"estimate": float(x.mean()), "confidence": confidence,
            "interval": [float(np.quantile(means, tail)), float(np.quantile(means, 1-tail))],
            "n": int(x.size), "method": "percentile bootstrap over supplied independent units",
            "seed": seed, "effect_size_cohens_d": float(x.mean()/x.std(ddof=1)) if x.std(ddof=1) else None}


def compare_experiments(first: dict, second: dict) -> dict:
    """Compare JSON-compatible reports without inferring statistical significance."""
    if not isinstance(first, dict) or not isinstance(second, dict):
        raise TypeError("reports must be objects")
    a, b = first.get("metrics", {}), second.get("metrics", {})
    if not isinstance(a, dict) or not isinstance(b, dict):
        a, b = {}, {}
    keys = sorted(set(a) | set(b))
    deltas = {key: (float(b[key])-float(a[key]) if key in a and key in b
                    and isinstance(a[key], (int, float)) and isinstance(b[key], (int, float))
                    else None) for key in keys}
    return {"report": "lifeos-experiment-comparison-v1", "metrics": {
                key: {"first": a.get(key), "second": b.get(key), "difference_second_minus_first": deltas[key]}
                for key in keys},
            "configuration_differences": {key: [first.get("configuration", {}).get(key),
                second.get("configuration", {}).get(key)] for key in sorted(set(first.get("configuration", {})) | set(second.get("configuration", {})))
                if first.get("configuration", {}).get(key) != second.get("configuration", {}).get(key)},
            "warning": "Descriptive comparison only; no significance or causal inference."}


def symbolic_regression(data: np.ndarray, target: np.ndarray, *, max_features: int = 8,
                        max_depth: int = 2, seed: int = 0) -> dict:
    """Bounded deterministic symbolic search using a safe, fixed expression grammar."""
    x, y = np.asarray(data, float), np.asarray(target, float)
    dataset_fingerprint(x, y)
    if not 1 <= max_features <= 64 or not 1 <= max_depth <= 3 or seed < 0:
        raise ValueError("max_features 1..64, max_depth 1..3, and seed >= 0 required")
    # Fixed-size held-out partition; no fitted normalization crosses the split.
    rng = np.random.default_rng(seed)
    order = rng.permutation(y.size)
    cut = max(2, min(y.size-1, int(.8*y.size)))
    train, test = order[:cut], order[cut:]
    expressions: list[tuple[str, np.ndarray, int]] = [(f"x{i+1}", x[:, i], 1) for i in range(min(x.shape[1], max_features))]
    expressions += [("1", np.ones(y.size), 1)]
    atoms = expressions[:]
    for depth in range(2, max_depth+1):
        new = []
        for name, values, _ in atoms:
            for fn, op in (("sin", np.sin), ("cos", np.cos), ("exp", lambda z: np.exp(np.clip(z,-20,20))),
                           ("logabs", lambda z: np.log1p(np.abs(z)))):
                with np.errstate(all="ignore"):
                    result = op(values)
                if np.isfinite(result).all(): new.append((f"{fn}({name})", result, depth+1))
        for i, (left, lv, _) in enumerate(atoms):
            for right, rv, _ in atoms[i:]:
                for symbol, op in (("+", np.add), ("-", np.subtract), ("*", np.multiply), ("/", np.divide)):
                    with np.errstate(all="ignore"):
                        result = op(lv, rv) if symbol != "/" else np.divide(lv, rv, out=np.zeros_like(lv), where=np.abs(rv)>1e-10)
                    if np.isfinite(result).all() and np.max(np.abs(result)) < 1e12:
                        new.append((f"({left}{symbol}{right})", result, depth+1))
        # Keep search bounded and reproducible, favor nonconstant low-complexity candidates.
        atoms = new[:max_features*16]
        expressions.extend(atoms)
    candidates=[]
    for name, feature, complexity in expressions:
        design=np.column_stack((np.ones(y.size), feature))
        coef=np.linalg.lstsq(design[train], y[train], rcond=None)[0]
        pred=design @ coef
        rmse=float(np.sqrt(np.mean((pred[test]-y[test])**2))) if test.size else math.inf
        candidates.append((rmse + .001*complexity, name, rmse, complexity, coef))
    score, name, rmse, complexity, coef=min(candidates, key=lambda item:(item[0],item[3],item[1]))
    return {"report":"lifeos-symbolic-search-v1", "expression": f"{coef[0]:.12g} + ({coef[1]:.12g})*{name}",
            "feature_expression":name,"held_out_rmse":rmse,"complexity":complexity,"complexity_penalized_score":score,
            "n_train":int(train.size),"n_test":int(test.size),"seed":seed,
            "warning":"Bounded grammar search; exploratory only, not validated equation or physical law."}


def export_bundle(report: dict, configuration: dict, output: str | Path) -> dict:
    """Write a deterministic ZIP with JSON payloads, hashes, and a manifest."""
    if not isinstance(report, dict) or not isinstance(configuration, dict):
        raise TypeError("report and configuration must be objects")
    files = {"report.json": json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n",
             "configuration.json": json.dumps(configuration, sort_keys=True, indent=2, allow_nan=False)+"\n"}
    manifest = {"format":"lifeos-reproducibility-bundle-v1", "files": {
        name: hashlib.sha256(content.encode()).hexdigest() for name, content in files.items()},
        "authenticity":"Hashes detect byte changes only; they do not establish authenticity."}
    files["manifest.json"] = json.dumps(manifest, sort_keys=True, indent=2)+"\n"
    path=Path(output); path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path,"w",compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in sorted(files.items()):
            info=zipfile.ZipInfo(name, date_time=(1980,1,1,0,0,0)); info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o600 << 16
            archive.writestr(info,content.encode())
    return {"path":str(path),"manifest":manifest}


def validate_bundle(path: str | Path) -> dict:
    """Validate ZIP member safety and the manifest's SHA-256 content hashes."""
    with zipfile.ZipFile(path) as archive:
        names=archive.namelist()
        if len(names)!=len(set(names)) or any(Path(n).is_absolute() or ".." in Path(n).parts for n in names):
            raise ValueError("unsafe or duplicate bundle members")
        manifest=json.loads(archive.read("manifest.json"))
        checks={name: hashlib.sha256(archive.read(name)).hexdigest()==digest
                for name,digest in manifest["files"].items()}
    return {"valid":bool(checks) and all(checks.values()),"checks":checks,
            "authenticity":"Hash validation is not proof of authenticity."}
