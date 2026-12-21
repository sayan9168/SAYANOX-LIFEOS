import json
from lifeos.audit import audit_registry
from lifeos.experiments import register_experiment

def test_registry_audit_detects_modified_report(tmp_path):
    report = tmp_path / "report.json"
    registry = tmp_path / "registry.json"
    report.write_text(json.dumps({"metric": 1}), encoding="utf-8")
    register_experiment(report, registry, name="audit")
    assert audit_registry(registry)["integrity_ok"] is True
    report.write_text(json.dumps({"metric": 2}), encoding="utf-8")
    result = audit_registry(registry)
    assert result["hash_mismatches"] == 1
    assert result["integrity_ok"] is False

def test_registry_audit_marks_missing_artifacts_unverifiable(tmp_path):
    report = tmp_path / "gone.json"
    registry = tmp_path / "registry.json"
    report.write_text("{}", encoding="utf-8")
    register_experiment(report, registry, name="missing")
    report.unlink()
    result = audit_registry(registry)
    assert result["unverifiable_artifacts"] == 1
    assert result["integrity_ok"] is False

def test_missing_registry_is_empty_and_valid(tmp_path):
    result = audit_registry(tmp_path / "absent.json")
    assert result["records_checked"] == 0
    assert result["integrity_ok"] is True
