import pytest

from lifeos.stability import analyze_lotka_volterra_stability


def test_lotka_volterra_coexistence_equilibrium_is_linear_center():
    result = analyze_lotka_volterra_stability(
        {"alpha": 1.5, "beta": 0.5, "gamma": 2.0, "delta": 0.25}
    )
    assert result["equilibrium"] == {"prey": 8.0, "predator": 3.0}
    assert result["classification"] == "linear_center_neutrally_stable"
    assert result["angular_frequency"] == pytest.approx((3.0) ** 0.5)
    assert all(abs(item["real"]) < 1e-10 for item in result["eigenvalues"])


def test_stability_rejects_invalid_rates():
    with pytest.raises(ValueError):
        analyze_lotka_volterra_stability({"alpha": 1, "beta": 0, "gamma": 1, "delta": 1})
    with pytest.raises(TypeError):
        analyze_lotka_volterra_stability([])
