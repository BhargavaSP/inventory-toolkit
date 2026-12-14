"""Tests for safety stock and reorder point."""

import pytest
from inventory_toolkit import safety_stock, reorder_point


# safety_stock tests

def test_safety_stock_95_service_level():
    # Z(0.95) ≈ 1.6449; SS = 1.6449 × 50 × sqrt(9) = 246.73
    result = safety_stock(demand_std=50, lead_time=9, service_level=0.95)
    assert round(result, 1) == 246.7


def test_safety_stock_99_service_level_higher_than_95():
    ss_95 = safety_stock(demand_std=50, lead_time=9, service_level=0.95)
    ss_99 = safety_stock(demand_std=50, lead_time=9, service_level=0.99)
    assert ss_99 > ss_95


def test_safety_stock_zero_demand_std_returns_zero():
    assert safety_stock(demand_std=0, lead_time=9, service_level=0.95) == 0.0


def test_safety_stock_rejects_negative_demand_std():
    with pytest.raises(ValueError, match="demand_std cannot be negative"):
        safety_stock(demand_std=-10, lead_time=9, service_level=0.95)


def test_safety_stock_rejects_negative_lead_time():
    with pytest.raises(ValueError, match="lead_time cannot be negative"):
        safety_stock(demand_std=50, lead_time=-5, service_level=0.95)


def test_safety_stock_rejects_service_level_out_of_bounds():
    with pytest.raises(ValueError, match="service_level must be between 0 and 1"):
        safety_stock(demand_std=50, lead_time=9, service_level=1.5)
    with pytest.raises(ValueError, match="service_level must be between 0 and 1"):
        safety_stock(demand_std=50, lead_time=9, service_level=0)


# reorder_point tests

def test_reorder_point_classical_formula():
    # ROP = 100 × 7 + 50 = 750
    result = reorder_point(avg_demand=100, lead_time=7, safety_stock_value=50)
    assert result == 750.0


def test_reorder_point_with_zero_safety_stock():
    # ROP = 100 × 7 + 0 = 700
    result = reorder_point(avg_demand=100, lead_time=7)
    assert result == 700.0


def test_reorder_point_zero_lead_time_returns_safety_stock():
    assert reorder_point(avg_demand=100, lead_time=0, safety_stock_value=50) == 50.0


def test_reorder_point_rejects_negative_avg_demand():
    with pytest.raises(ValueError, match="avg_demand cannot be negative"):
        reorder_point(avg_demand=-100, lead_time=7, safety_stock_value=50)


def test_reorder_point_rejects_negative_lead_time():
    with pytest.raises(ValueError, match="lead_time cannot be negative"):
        reorder_point(avg_demand=100, lead_time=-7, safety_stock_value=50)


def test_reorder_point_rejects_negative_safety_stock():
    with pytest.raises(ValueError, match="safety_stock_value cannot be negative"):
        reorder_point(avg_demand=100, lead_time=7, safety_stock_value=-50)
