import numpy as np
import pytest
from lifeos.forecast import forward_chaining_validation

def test_forward_chaining_uses_only_past_rows():
    x = np.arange(20, dtype=float).reshape(-1, 1)
    y = 2.0 * x[:, 0] + 1.0
    result = forward_chaining_validation(x, y, n_splits=4, degree=1, threshold=0.0)
    for fold in result["folds"]:
        assert fold["train_end_exclusive"] == fold["test_start"]
        assert fold["n_train"] == fold["train_end_exclusive"]
    assert result["method"].startswith("expanding-window")

def test_forward_chaining_is_deterministic():
    x = np.arange(16, dtype=float).reshape(-1, 1)
    y = np.sin(x[:, 0])
    assert forward_chaining_validation(x, y, n_splits=3) == forward_chaining_validation(x, y, n_splits=3)

def test_forward_chaining_rejects_invalid_data():
    with pytest.raises(ValueError):
        forward_chaining_validation(np.ones((5, 1)), np.ones(5), n_splits=2)

def test_forward_chaining_rejects_empty_test_blocks():
    x = np.arange(6, dtype=float).reshape(-1, 1)
    with pytest.raises(ValueError, match="empty test blocks"):
        forward_chaining_validation(x, np.arange(6, dtype=float), n_splits=4)
