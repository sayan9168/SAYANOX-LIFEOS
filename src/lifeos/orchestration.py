"""Deterministic local experiment orchestration with explicit failure records."""
from __future__ import annotations
from datetime import UTC, datetime
from collections.abc import Callable
import hashlib
import json

def run_experiment_plan(plan: list[dict], runners: dict[str, Callable[[dict], dict]]) -> dict:
    """Execute a validated ordered plan; never silently skip a failed experiment."""
    if not isinstance(plan, list) or not plan:
        raise ValueError("plan must be a non-empty list")
    if not isinstance(runners, dict):
        raise TypeError("runners must be a mapping")
    seen = set()
    results = []
    for index, item in enumerate(plan):
        if not isinstance(item, dict):
            raise TypeError("each plan item must be an object")
        experiment_id = item.get("id")
        kind = item.get("kind")
        config = item.get("config", {})
        if not isinstance(experiment_id, str) or not experiment_id.strip():
            raise ValueError("each experiment needs a non-empty string id")
        if experiment_id in seen:
            raise ValueError(f"duplicate experiment id: {experiment_id}")
        seen.add(experiment_id)
        if not isinstance(kind, str) or kind not in runners:
            raise ValueError(f"no runner registered for experiment kind: {kind!r}")
        if not isinstance(config, dict):
            raise TypeError("experiment config must be an object")
        encoded = json.dumps({"id": experiment_id, "kind": kind, "config": config},
                             sort_keys=True, separators=(",", ":"), allow_nan=False)
        digest = hashlib.sha256(encoded.encode()).hexdigest()
        started = datetime.now(UTC).isoformat()
        try:
            output = runners[kind](dict(config))
            if not isinstance(output, dict):
                raise TypeError("experiment runner must return a dictionary")
            results.append({"id": experiment_id, "kind": kind, "status": "success",
                            "config_sha256": digest, "started_at_utc": started,
                            "result": output})
        except Exception as exc:  # noqa: BLE001 - persist runner failures in the plan report
            results.append({"id": experiment_id, "kind": kind, "status": "failed",
                            "config_sha256": digest, "started_at_utc": started,
                            "error_type": type(exc).__name__, "error": str(exc)})
            break
    return {"report": "lifeos-experiment-plan-v1", "status":
            "failed" if any(x["status"] == "failed" for x in results) else "completed",
            "planned": len(plan), "executed": len(results), "results": results,
            "warning": "Runs are sequential and local; timestamps are observational metadata, not reproducibility inputs."}
