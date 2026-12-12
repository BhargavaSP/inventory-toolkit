"""Tests for eoq module."""

import pytest
from inventory_toolkit import eoq


def test_eoq_classical_formula():
    result = eoq(annual_demand=1000, order_cost=50, holding_cost=2)
    assert round(result, 1) == 223.6


def test_eoq_returns_float():
    result = eoq(annual_demand=1000, order_cost=50, holding_cost=2)
    assert isinstance(result, float)


def test_eoq_rejects_negative_demand():
    with pytest.raises(ValueError, match="annual_demand must be positive"):
        eoq(annual_demand=-100, order_cost=50, holding_cost=2)


def test_eoq_rejects_zero_holding_cost():
    with pytest.raises(ValueError, match="holding_cost must be positive"):
        eoq(annual_demand=1000, order_cost=50, holding_cost=0)


def test_eoq_accepts_zero_order_cost():
    result = eoq(annual_demand=1000, order_cost=0, holding_cost=2)
    assert result == 0.0
