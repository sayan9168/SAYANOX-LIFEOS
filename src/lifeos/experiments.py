"""Content-addressed experiment registry and provenance helpers."""
from __future__ import annotations
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

def sha256_file(path: str | Path) -> str:
    """Return the SHA-256 digest of a file without loading it all into memory."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def canonical_json(value: Any) -> str:
    """Serialize JSON-compatible values deterministically."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def register_experiment(report_path: str | Path, registry_path: str | Path, *, name: str,
                        dataset_path: str | Path | None = None,
                        metadata: dict[str, Any] | None = None) -> dict:
    """Append a provenance record; duplicate report/config pairs are idempotent."""
    report_file = Path(report_path)
    if not report_file.is_file():
        raise FileNotFoundError(report_file)
    report = json.loads(report_file.read_text(encoding="utf-8"))
    if not isinstance(report, dict):
        raise TypeError("experiment report must contain a JSON object")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("name must be a non-empty string")
    if metadata is not None and not isinstance(metadata, dict):
        raise TypeError("metadata must be a JSON object")
    report_hash = sha256_file(report_file)
    dataset_file = Path(dataset_path) if dataset_path is not None else None
    dataset_hash = sha256_file(dataset_file) if dataset_file is not None else None
    payload = {"name": name.strip(), "report_sha256": report_hash,
        "dataset_sha256": dataset_hash, "metadata": metadata or {}}
    experiment_id = hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()[:16]
    record = {"experiment_id": experiment_id, **payload, "report_path": str(report_file),
        "dataset_path": str(dataset_file) if dataset_file is not None else None,
        "registered_at_utc": datetime.now(UTC).isoformat(),
        "report_type": report.get("report", report.get("system", "unspecified"))}
    registry = Path(registry_path)
    registry.parent.mkdir(parents=True, exist_ok=True)
    entries = []
    if registry.exists():
        loaded = json.loads(registry.read_text(encoding="utf-8"))
        if not isinstance(loaded, list):
            raise ValueError("registry must contain a JSON array")
        entries = loaded
    existing = next((item for item in entries if item.get("experiment_id") == experiment_id), None)
    if existing is not None:
        return {"record": existing, "created": False, "registry_path": str(registry)}
    entries.append(record)
    registry.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"record": record, "created": True, "registry_path": str(registry)}

def list_experiments(registry_path: str | Path) -> list[dict]:
    """Read a registry; a missing registry is an empty collection."""
    path = Path(registry_path)
    if not path.exists():
        return []
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or any(not isinstance(item, dict) for item in entries):
        raise ValueError("registry must contain an array of experiment objects")
    return entries
