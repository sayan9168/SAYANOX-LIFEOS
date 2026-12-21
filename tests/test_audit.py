import json
from lifeos.audit import audit_registry
from lifeos.experiments import register_experiment

def test_registry_audit_detects_modified_report(tmp_path):
    report, dataset, registry = tmp_path / "report.json", tmp_path / "data.csv", tmp_path / "registry.json"
    report.write_text(json.dumps({"score": 1}), encoding="utf-8")
    dataset.write_text("x\n1\n", encoding="utf-8")
    register_experiment(report, registry, name="audit", dataset_path=dataset)
    assert audit_registry(registry)["integrity_ok"] is True
    report.write_text(json.dumps({"score": 2}), encoding="utf-8")
    result = audit_registry(registry)
    assert result["hash_mismatches"] == 1
    assert result["integrity_ok"] is False

def test_registry_audit_handles_missing_registry(tmp_path):
    result = audit_registry(tmp_path / "missing.json")
    assert result["records_checked"] == 0
    assert result["integrity_ok"] is True
