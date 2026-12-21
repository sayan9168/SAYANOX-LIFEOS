import numpy as np
import pytest
from lifeos.research import (bootstrap_mean_interval, compare_experiments, dataset_fingerprint,
    export_bundle, propose_hypothesis, symbolic_regression, validate_bundle)


def test_hypothesis_is_falsifiable_and_tentative():
    x=np.arange(8.).reshape(-1,1); y=2*x[:,0]
    h=propose_hypothesis(x,y,{"terms":[{"term":"x1","coefficient":2}],"r2_in_sample":1.})
    assert h["status"] == "unvalidated_proposal" and h["falsification_criteria"]
    assert len(h["evidence"]["dataset_sha256"]) == 64


def test_symbolic_search_deterministic_heldout():
    x=np.linspace(-2,2,50).reshape(-1,1); y=3*x[:,0]+1
    a=symbolic_regression(x,y,max_depth=1,seed=5)
    assert a == symbolic_regression(x,y,max_depth=1,seed=5)
    assert a["n_test"] > 0 and np.isfinite(a["held_out_rmse"])


def test_bootstrap_and_input_edges():
    assert bootstrap_mean_interval([1,2,3],seed=2,n_bootstrap=200) == bootstrap_mean_interval([1,2,3],seed=2,n_bootstrap=200)
    with pytest.raises(ValueError): bootstrap_mean_interval([1])
    with pytest.raises(ValueError): dataset_fingerprint([[np.nan]],[1])


def test_report_comparison_and_deterministic_bundle(tmp_path):
    a={"metrics":{"rmse":2},"configuration":{"seed":1}}
    b={"metrics":{"rmse":1},"configuration":{"seed":2}}
    comparison=compare_experiments(a,b)
    assert comparison["metrics"]["rmse"]["difference_second_minus_first"] == -1
    p,q=tmp_path/"a.zip",tmp_path/"b.zip"
    export_bundle(a,{"seed":1},p); export_bundle(a,{"seed":1},q)
    assert p.read_bytes()==q.read_bytes()
    assert validate_bundle(p)["valid"]
    with pytest.raises(TypeError): compare_experiments([],b)
