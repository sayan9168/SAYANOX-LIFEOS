import numpy as np
import pytest
from lifeos.validation import compare_sparse_models, equation_recovery_metrics


def test_model_comparison_is_reproducible():
    x=np.linspace(-2,2,100).reshape(-1,1); y=1.5+2*x[:,0]
    a=compare_sparse_models(x,y,thresholds=(0.0,0.01,0.1),degree=1)
    assert a == compare_sparse_models(x,y,thresholds=(0.0,0.01,0.1),degree=1)
    assert len(a["candidates"]) == 3
    assert a["selected_threshold"] in (0.0,0.01,0.1)


def test_model_comparison_rejects_invalid_input():
    with pytest.raises(ValueError): compare_sparse_models(np.ones((4,1)),np.ones(3))
    with pytest.raises(ValueError): compare_sparse_models(np.ones((4,1)),np.ones(4),thresholds=())


def test_equation_recovery_perfect_score():
    r=equation_recovery_metrics({"1":2.0,"x1":3.0},
        [{"term":"1","coefficient":2.0},{"term":"x1","coefficient":3.0}])
    assert r["support_precision"] == r["support_recall"] == r["support_f1"] == 1.0
    assert r["coefficient_rmse_over_union_support"] == 0.0


def test_equation_recovery_penalizes_wrong_support():
    r=equation_recovery_metrics({"x1":2.0,"x2":1.0},
        [{"term":"x1","coefficient":2.1},{"term":"x3","coefficient":0.5}])
    assert (r["true_positive"],r["false_positive"],r["false_negative"]) == (1,1,1)
    assert r["support_f1"] == pytest.approx(0.5)


def test_equation_recovery_rejects_nan():
    with pytest.raises(ValueError): equation_recovery_metrics({"x1":float("nan")},[])
