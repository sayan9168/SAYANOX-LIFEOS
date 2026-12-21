import json

import pytest

from lifeos.experiments import list_experiments, register_experiment, sha256_file


def test_register_experiment_records_hashes_and_is_idempotent(tmp_path):
    report = tmp_path / "report.json"
    dataset = tmp_path / "data.csv"
    registry = tmp_path / "registry.json"
    report.write_text(json.dumps({"report": "test-report", "score": 0.5}), encoding="utf-8")
    dataset.write_text("x,y\n1,2\n", encoding="utf-8")
    first = register_experiment(report, registry, name="baseline", dataset_path=dataset,
                                metadata={"seed": 7})
    second = register_experiment(report, registry, name="baseline", dataset_path=dataset,
                                 metadata={"seed": 7})
    assert first["created"] is True
    assert second["created"] is False
    assert first["record"]["report_sha256"] == sha256_file(report)
    assert first["record"]["dataset_sha256"] == sha256_file(dataset)
    assert len(list_experiments(registry)) == 1


def test_register_requires_json_object_and_valid_name(tmp_path):
    report = tmp_path / "bad.json"
    report.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError):
        register_experiment(report, tmp_path / "registry.json", name="bad")
    report.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError):
        register_experiment(report, tmp_path / "registry.json", name=" ")


def test_missing_registry_is_empty(tmp_path):
    assert list_experiments(tmp_path / "missing.json") == []
