"""Integrity checks for locally registered LIFEOS experiment artifacts."""
from __future__ import annotations
from pathlib import Path
from lifeos.experiments import list_experiments, sha256_file

def audit_registry(registry_path: str | Path) -> dict:
    """Check recorded artifact hashes; missing legacy paths are reported as unverifiable."""
    records = list_experiments(registry_path)
    checked = []
    for record in records:
        item = {"experiment_id": record.get("experiment_id"), "name": record.get("name")}
        report_path, expected_report = record.get("report_path"), record.get("report_sha256")
        if report_path and expected_report and Path(report_path).is_file():
            item["report_status"] = "match" if sha256_file(report_path) == expected_report else "mismatch"
        else:
            item["report_status"] = "unverifiable"
        dataset_path, expected_dataset = record.get("dataset_path"), record.get("dataset_sha256")
        if expected_dataset is None:
            item["dataset_status"] = "not_recorded"
        elif dataset_path and Path(dataset_path).is_file():
            item["dataset_status"] = "match" if sha256_file(dataset_path) == expected_dataset else "mismatch"
        else:
            item["dataset_status"] = "unverifiable"
        checked.append(item)
    mismatches = sum(item[key] == "mismatch" for item in checked
                     for key in ("report_status", "dataset_status"))
    unverifiable = sum(item[key] == "unverifiable" for item in checked
                       for key in ("report_status", "dataset_status"))
    return {"report": "lifeos-registry-integrity-audit-v1.0",
        "registry_path": str(registry_path), "records_checked": len(checked),
        "hash_mismatches": mismatches, "unverifiable_artifacts": unverifiable,
        "records": checked, "integrity_ok": mismatches == 0 and unverifiable == 0,
        "limitations": ["Matching hashes confirm byte equality, not authenticity.",
            "Relative paths are interpreted from the current working directory.",
            "Legacy records without dataset paths cannot have dataset hashes rechecked."]}
