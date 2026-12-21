"""Verify locally registered report and dataset fingerprints."""
from __future__ import annotations
from pathlib import Path
from lifeos.experiments import list_experiments, sha256_file

def audit_registry(registry_path: str | Path) -> dict:
    """Classify registered artifacts as matching, mismatched or unverifiable."""
    records = list_experiments(registry_path)
    checked = []
    for record in records:
        item = {"experiment_id": record.get("experiment_id"), "name": record.get("name")}
        report_path, expected = record.get("report_path"), record.get("report_sha256")
        item["report_status"] = (
            "match" if report_path and expected and Path(report_path).is_file()
            and sha256_file(report_path) == expected else
            "mismatch" if report_path and expected and Path(report_path).is_file()
            else "unverifiable"
        )
        dataset_path, expected_dataset = record.get("dataset_path"), record.get("dataset_sha256")
        if expected_dataset is None:
            item["dataset_status"] = "not_recorded"
        elif dataset_path and Path(dataset_path).is_file():
            item["dataset_status"] = (
                "match" if sha256_file(dataset_path) == expected_dataset else "mismatch"
            )
        else:
            item["dataset_status"] = "unverifiable"
        checked.append(item)
    statuses = [item[key] for item in checked
                for key in ("report_status", "dataset_status")]
    mismatches = statuses.count("mismatch")
    unverifiable = statuses.count("unverifiable")
    return {
        "report": "lifeos-registry-integrity-audit-v1.0",
        "registry_path": str(registry_path),
        "records_checked": len(checked),
        "hash_mismatches": mismatches,
        "unverifiable_artifacts": unverifiable,
        "records": checked,
        "integrity_ok": mismatches == 0 and unverifiable == 0,
        "limitations": [
            "Matching hashes confirm byte equality, not authenticity.",
            "Relative paths are resolved from the current working directory.",
            "Legacy records without stored dataset hashes cannot have datasets rechecked.",
        ],
    }
