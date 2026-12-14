"""Tests for abc_xyz segmentation."""

import numpy as np
import pandas as pd
import pytest

from inventory_toolkit import abc_xyz


@pytest.fixture
def simple_df():
    data = []
    for p, d in enumerate([100, 102, 98, 100]):
        data.append({"sku": "A", "period": p, "units": d, "revenue": d * 50})
    for p, d in enumerate([40, 60, 30, 70]):
        data.append({"sku": "B", "period": p, "units": d, "revenue": d * 10})
    for p, d in enumerate([5, 0, 20, 1]):
        data.append({"sku": "C", "period": p, "units": d, "revenue": d * 5})
    return pd.DataFrame(data)


@pytest.fixture
def zero_demand_df():
    data = [
        {"sku": "ZERO", "period": 0, "units": 0, "revenue": 10},
        {"sku": "ZERO", "period": 1, "units": 0, "revenue": 10},
        {"sku": "OK",   "period": 0, "units": 50, "revenue": 500},
        {"sku": "OK",   "period": 1, "units": 50, "revenue": 500},
    ]
    return pd.DataFrame(data)


def test_returns_dataframe(simple_df):
    out = abc_xyz(simple_df, "sku", "revenue", "units", "period")
    assert isinstance(out, pd.DataFrame)


def test_output_columns(simple_df):
    out = abc_xyz(simple_df, "sku", "revenue", "units", "period")
    expected = {"sku", "total_revenue", "mean_demand", "cv", "abc", "xyz", "segment"}
    assert expected.issubset(out.columns)


def test_one_row_per_sku(simple_df):
    out = abc_xyz(simple_df, "sku", "revenue", "units", "period")
    assert len(out) == simple_df["sku"].nunique()


def test_sorted_by_revenue_desc(simple_df):
    out = abc_xyz(simple_df, "sku", "revenue", "units", "period")
    revs = out["total_revenue"].tolist()
    assert revs == sorted(revs, reverse=True)


def test_a_class_is_top_revenue(simple_df):
    out = abc_xyz(simple_df, "sku", "revenue", "units", "period")
    top_sku = out.iloc[0]["sku"]
    assert top_sku == "A"
    assert out.iloc[0]["abc"] == "A"


def test_low_cv_gets_x(simple_df):
    out = abc_xyz(simple_df, "sku", "revenue", "units", "period")
    row = out[out["sku"] == "A"].iloc[0]
    assert row["xyz"] == "X"


def test_segment_is_abc_plus_xyz(simple_df):
    out = abc_xyz(simple_df, "sku", "revenue", "units", "period")
    for _, row in out.iterrows():
        assert row["segment"] == row["abc"] + row["xyz"]


def test_zero_demand_sku_is_z(zero_demand_df):
    out = abc_xyz(zero_demand_df, "sku", "revenue", "units", "period")
    row = out[out["sku"] == "ZERO"].iloc[0]
    assert row["xyz"] == "Z"
    assert pd.isna(row["cv"])


def test_custom_abc_cutoffs(simple_df):
    out = abc_xyz(simple_df, "sku", "revenue", "units", "period",
                  abc_cutoffs=(0.10, 0.50))
    assert (out["abc"] == "A").sum() <= 1


def test_custom_xyz_cutoffs(simple_df):
    out = abc_xyz(simple_df, "sku", "revenue", "units", "period",
                  xyz_cutoffs=(0.01, 0.10))
    assert (out["xyz"] == "X").sum() == 0


def test_missing_column_raises(simple_df):
    with pytest.raises(ValueError, match="Missing columns"):
        abc_xyz(simple_df, "sku", "revenue", "DEMAND_TYPO", "period")


def test_empty_df_raises():
    empty = pd.DataFrame(columns=["sku", "revenue", "units", "period"])
    with pytest.raises(ValueError, match="empty"):
        abc_xyz(empty, "sku", "revenue", "units", "period")


def test_single_period_raises():
    df = pd.DataFrame([{"sku": "A", "period": 0, "units": 10, "revenue": 100}])
    with pytest.raises(ValueError, match="fewer than 2 periods"):
        abc_xyz(df, "sku", "revenue", "units", "period")


def test_bad_abc_cutoffs_raise(simple_df):
    with pytest.raises(ValueError, match="abc_cutoffs"):
        abc_xyz(simple_df, "sku", "revenue", "units", "period",
                abc_cutoffs=(0.9, 0.8))


def test_zero_total_revenue_raises():
    df = pd.DataFrame([
        {"sku": "A", "period": 0, "units": 10, "revenue": 0},
        {"sku": "A", "period": 1, "units": 10, "revenue": 0},
    ])
    with pytest.raises(ValueError, match="Total revenue"):
        abc_xyz(df, "sku", "revenue", "units", "period")