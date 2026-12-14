"""Tests for Monte Carlo demand simulation."""

import pytest

from inventory_toolkit import monte_carlo, safety_stock


def test_returns_dict_with_expected_keys():
    out = monte_carlo(100, 20, 7, seed=42)
    expected = {"mean_ltd", "std_ltd", "percentiles", "n_sims", "lead_time_periods"}
    assert expected.issubset(out.keys())


def test_mean_ltd_close_to_analytical():
    out = monte_carlo(100, 20, 7, n_sims=20_000, seed=42)
    # Analytical mean LTD = mean_demand * lead_time = 700
    # Clipping at zero introduces small positive bias; allow 2% tolerance
    assert abs(out["mean_ltd"] - 700) / 700 < 0.02


def test_std_ltd_close_to_analytical():
    out = monte_carlo(100, 20, 7, n_sims=20_000, seed=42)
    # Analytical std LTD = demand_std * sqrt(lead_time) = 20 * sqrt(7)
    expected_std = 20 * (7 ** 0.5)
    assert abs(out["std_ltd"] - expected_std) / expected_std < 0.05


def test_default_service_levels():
    out = monte_carlo(100, 20, 7, seed=42)
    assert set(out["percentiles"].keys()) == {0.50, 0.90, 0.95, 0.99}


def test_custom_service_levels():
    out = monte_carlo(100, 20, 7, service_levels=[0.80, 0.975], seed=42)
    assert set(out["percentiles"].keys()) == {0.80, 0.975}


def test_percentiles_are_monotonic():
    out = monte_carlo(100, 20, 7, seed=42)
    pcts = out["percentiles"]
    values = [pcts[k] for k in sorted(pcts.keys())]
    assert values == sorted(values)


def test_seed_reproducible():
    a = monte_carlo(100, 20, 7, seed=42)
    b = monte_carlo(100, 20, 7, seed=42)
    assert a["mean_ltd"] == b["mean_ltd"]
    assert a["percentiles"] == b["percentiles"]


def test_different_seeds_differ():
    a = monte_carlo(100, 20, 7, seed=1)
    b = monte_carlo(100, 20, 7, seed=2)
    assert a["mean_ltd"] != b["mean_ltd"]


def test_percentile_vs_analytical_safety_stock():
    """MC 95th percentile should approximate analytical ROP at 95% service."""
    out = monte_carlo(100, 20, 7, n_sims=50_000, service_levels=[0.95], seed=42)
    analytical_ss = safety_stock(20, 7, service_level=0.95)
    analytical_rop = 100 * 7 + analytical_ss
    # Allow 3% tolerance for clipping + sampling error
    assert abs(out["percentiles"][0.95] - analytical_rop) / analytical_rop < 0.03


def test_lead_time_periods_in_output():
    out = monte_carlo(100, 20, 10, seed=42)
    assert out["lead_time_periods"] == 10


def test_fractional_lead_time_rounds_up():
    out = monte_carlo(100, 20, 7.3, seed=42)
    assert out["lead_time_periods"] == 8


def test_rejects_negative_mean():
    with pytest.raises(ValueError, match="mean_demand"):
        monte_carlo(-1, 20, 7)


def test_rejects_negative_std():
    with pytest.raises(ValueError, match="demand_std"):
        monte_carlo(100, -1, 7)


def test_rejects_zero_lead_time():
    with pytest.raises(ValueError, match="lead_time"):
        monte_carlo(100, 20, 0)


def test_rejects_service_level_out_of_bounds():
    with pytest.raises(ValueError, match="service_levels"):
        monte_carlo(100, 20, 7, service_levels=[0.95, 1.5])