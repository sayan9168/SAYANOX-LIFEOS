import numpy as np
import pytest
from lifeos.discovery import polynomial_library, sparse_fit


def test_polynomial_features():
    matrix, names = polynomial_library(np.array([[1., 2.], [2., 3.]]), 2)
    assert matrix.shape == (2, 6)
    assert names == ["1", "x1", "x2", "x1^2", "x1*x2", "x2^2"]


def test_linear_relation_recovered():
    x = np.linspace(-2, 2, 100).reshape(-1, 1)
    result = sparse_fit(x, 3*x[:, 0]+2, degree=1, threshold=1e-8)
    terms = {item["term"]: item["coefficient"] for item in result["terms"]}
    assert terms["1"] == pytest.approx(2)
    assert terms["x1"] == pytest.approx(3)
    assert result["r2_in_sample"] == pytest.approx(1)


def test_rejects_shape_mismatch():
    with pytest.raises(ValueError):
        sparse_fit(np.ones((5, 2)), np.ones(4))
