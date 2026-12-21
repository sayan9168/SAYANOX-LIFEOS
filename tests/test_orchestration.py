import pytest
from lifeos.orchestration import run_experiment_plan

def test_plan_runs_in_order_and_hashes_config():
    seen = []
    def runner(config):
        seen.append(config["value"])
        return {"doubled": config["value"] * 2}
    result = run_experiment_plan(
        [{"id":"a","kind":"double","config":{"value":2}},
         {"id":"b","kind":"double","config":{"value":3}}],
        {"double": runner})
    assert seen == [2, 3]
    assert result["status"] == "completed"
    assert result["executed"] == 2
    assert result["results"][0]["result"]["doubled"] == 4
    assert len(result["results"][0]["config_sha256"]) == 64

def test_plan_stops_after_failure_and_records_it():
    def fail(_config):
        raise RuntimeError("controlled failure")
    result = run_experiment_plan(
        [{"id":"a","kind":"fail"},{"id":"b","kind":"fail"}], {"fail": fail})
    assert result["status"] == "failed"
    assert result["executed"] == 1
    assert result["results"][0]["error_type"] == "RuntimeError"

def test_plan_rejects_duplicate_ids_and_unknown_runner():
    with pytest.raises(ValueError):
        run_experiment_plan([{"id":"x","kind":"ok"},{"id":"x","kind":"ok"}], {"ok":lambda _: {}})
    with pytest.raises(ValueError):
        run_experiment_plan([{"id":"x","kind":"missing"}], {})

def test_plan_rejects_non_json_configuration():
    with pytest.raises(ValueError):
        run_experiment_plan([{"id":"x","kind":"ok","config":{"bad":float("nan")}}], {"ok":lambda _: {}})
