"""Tests for forecast_segment."""

import numpy as np
import pandas as pd
import pytest

from inventory_toolkit import forecast_segment


@pytest.fixture
def two_sku_history():
    """SKU A: stable (low CV). SKU B: erratic (high CV)."""
    rows = []
    for p, d in enumerate([100, 102, 98, 101, 100, 99, 103, 100]):
        rows.append({"sku": "A", "period": p, "demand": d})
    for p, d in enumerate([10, 80, 5, 90, 15, 70, 20, 60]):
        rows.append({"sku": "B", "period": p, "demand": d})
    return pd.DataFrame(rows)


@pytest.fixture
def segmented_history(two_sku_history):
    """Add an explicit segment column."""
    df = two_sku_history.copy()
    df["segment"] = df["sku"].map({"A": "AX", "B": "CZ"})
    return df


# ---------- shape ----------

def test_returns_dataframe(two_sku_history):
    out = forecast_segment(two_sku_history, "sku", "period", "demand")
    assert isinstance(out, pd.DataFrame)


def test_output_columns(two_sku_history):
    out = forecast_segment(two_sku_history, "sku", "period", "demand")
    assert set(out.columns) >= {"sku", "period", "forecast", "method"}


def test_row_count_matches_sku_times_horizon(two_sku_history):
    out = forecast_segment(two_sku_history, "sku", "period", "demand", horizon=6)
    assert len(out) == 2 * 6


def test_periods_are_1_to_horizon(two_sku_history):
    out = forecast_segment(two_sku_history, "sku", "period", "demand", horizon=4)
    for sku in ["A", "B"]:
        periods = sorted(out[out["sku"] == sku]["period"].tolist())
        assert periods == [1, 2, 3, 4]


# ---------- method behavior ----------

def test_naive_repeats_last_value(two_sku_history):
    out = forecast_segment(
        two_sku_history, "sku", "period", "demand", method="naive", horizon=3
    )
    a_forecasts = out[out["sku"] == "A"]["forecast"].tolist()
    assert all(v == 100 for v in a_forecasts)  # last value in A series


def test_moving_average_uses_window(two_sku_history):
    out = forecast_segment(
        two_sku_history, "sku", "period", "demand",
        method="moving_average", ma_window=4, horizon=1,
    )
    # Last 4 of A: [100, 99, 103, 100] -> mean = 100.5
    a_forecast = out[out["sku"] == "A"]["forecast"].iloc[0]
    assert a_forecast == pytest.approx(100.5)


def test_exponential_smoothing_flat_forecast(two_sku_history):
    out = forecast_segment(
        two_sku_history, "sku", "period", "demand",
        method="exponential_smoothing", alpha=0.3, horizon=3,
    )
    a_values = out[out["sku"] == "A"]["forecast"].tolist()
    # All horizon values equal (single ES is flat beyond level)
    assert len(set(a_values)) == 1


# ---------- auto routing ----------

def test_auto_with_cv_routes_stable_to_ma(two_sku_history):
    out = forecast_segment(two_sku_history, "sku", "period", "demand", method="auto")
    method_a = out[out["sku"] == "A"]["method"].iloc[0]
    assert method_a == "moving_average"


def test_auto_with_cv_routes_erratic_away_from_ma(two_sku_history):
    out = forecast_segment(two_sku_history, "sku", "period", "demand", method="auto")
    method_b = out[out["sku"] == "B"]["method"].iloc[0]
    assert method_b in {"exponential_smoothing", "naive"}


def test_auto_with_segment_x_uses_ma(segmented_history):
    out = forecast_segment(
        segmented_history, "sku", "period", "demand",
        method="auto", segment_col="segment",
    )
    method_a = out[out["sku"] == "A"]["method"].iloc[0]
    assert method_a == "moving_average"


def test_auto_with_segment_z_uses_naive(segmented_history):
    out = forecast_segment(
        segmented_history, "sku", "period", "demand",
        method="auto", segment_col="segment",
    )
    method_b = out[out["sku"] == "B"]["method"].iloc[0]
    assert method_b == "naive"


# ---------- validation ----------

def test_rejects_invalid_method(two_sku_history):
    with pytest.raises(ValueError, match="method must be"):
        forecast_segment(two_sku_history, "sku", "period", "demand", method="xgboost")


def test_rejects_zero_horizon(two_sku_history):
    with pytest.raises(ValueError, match="horizon"):
        forecast_segment(two_sku_history, "sku", "period", "demand", horizon=0)


def test_rejects_alpha_out_of_bounds(two_sku_history):
    with pytest.raises(ValueError, match="alpha"):
        forecast_segment(two_sku_history, "sku", "period", "demand", alpha=1.5)


def test_rejects_missing_segment_col(two_sku_history):
    with pytest.raises(ValueError, match="segment_col"):
        forecast_segment(
            two_sku_history, "sku", "period", "demand",
            method="auto", segment_col="missing",
        )


def test_rejects_short_series():
    df = pd.DataFrame([{"sku": "A", "period": 0, "demand": 100}])
    with pytest.raises(ValueError, match="fewer than 2"):
        forecast_segment(df, "sku", "period", "demand")