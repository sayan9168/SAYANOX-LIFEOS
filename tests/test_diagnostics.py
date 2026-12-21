import numpy as np
import pytest

from lifeos.diagnostics import blocked_cross_validation, residual_diagnostics


def test_blocked_cross_validation_is_reproducible_and_covers_all_rows():
    x = np.linspace(-1, 1, 60).reshape(-1, 1)
    y = 1.0 + 2.0 * x[:, 0]
    first = blocked_cross_validation(x, y, n_splits=5, degree=1, threshold=0.0)
    second = blocked_cross_validation(x, y, n_splits=5, degree=1, threshold=0.0)
    assert first == second
    assert sum(fold["n_test"] for fold in first["folds"]) == 60
    assert first["aggregate"]["rmse_mean"] < 1e-8
    assert len(first["out_of_fold_residuals"]) == 60


def test_blocked_cross_validation_rejects_invalid_shapes_and_folds():
    with pytest.raises(ValueError):
        blocked_cross_validation(np.ones((5, 1)), np.ones(4))
    with pytest.raises(ValueError):
        blocked_cross_validation(np.ones((5, 1)), np.ones(5), n_splits=1)


def test_residual_diagnostics_reproducible():
    residuals = np.linspace(-0.2, 0.2, 50)
    first = residual_diagnostics(residuals, n_bootstrap=200, seed=11)
    assert first == residual_diagnostics(residuals, n_bootstrap=200, seed=11)
    assert len(first["bootstrap_mean_interval_percentile_95"]) == 2


def test_residual_diagnostics_rejects_invalid_input():
    with pytest.raises(ValueError):
        residual_diagnostics([1.0, 2.0])
    with pytest.raises(ValueError):
        residual_diagnostics([1.0, 2.0, 3.0], n_bootstrap=10)
