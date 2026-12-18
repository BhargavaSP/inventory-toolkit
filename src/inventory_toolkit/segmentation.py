"""ABC-XYZ segmentation for SKU portfolios."""

from __future__ import annotations

import numpy as np
import pandas as pd


def abc_xyz(
    df: pd.DataFrame,
    sku_col: str,
    revenue_col: str,
    demand_col: str,
    period_col: str,
    abc_cutoffs: tuple[float, float] = (0.80, 0.95),
    xyz_cutoffs: tuple[float, float] = (0.50, 1.00),
) -> pd.DataFrame:
    """Classify SKUs by revenue Pareto (ABC) and demand variability (XYZ).

    Parameters
    ----------
    df : pd.DataFrame
        Long-format history with one row per (SKU, period).
    sku_col, revenue_col, demand_col, period_col : str
        Column names. Revenue is summed per SKU; demand is used for the
        coefficient of variation (CV = std / mean, sample std).
    abc_cutoffs : tuple[float, float], default (0.80, 0.95)
        Cumulative revenue share boundaries for A and B. A SKU is classed
        by the cumulative share before it is added.
    xyz_cutoffs : tuple[float, float], default (0.50, 1.00)
        CV boundaries: X if CV <= first, Y if CV <= second, else Z.

    Returns
    -------
    pd.DataFrame
        One row per SKU, sorted by revenue descending, with columns
        [sku_col, 'total_revenue', 'mean_demand', 'cv', 'abc', 'xyz',
        'segment']. SKUs with zero mean demand get Z.

    Raises
    ------
    ValueError
        On missing columns, empty input, invalid cutoffs, any SKU with
        fewer than 2 periods, or non-positive total revenue.
    """
    required = {sku_col, revenue_col, demand_col, period_col}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if df.empty:
        raise ValueError("Input DataFrame is empty")

    if not (0 < abc_cutoffs[0] < abc_cutoffs[1] < 1):
        raise ValueError("abc_cutoffs must satisfy 0 < a < b < 1")

    if not (0 < xyz_cutoffs[0] < xyz_cutoffs[1]):
        raise ValueError("xyz_cutoffs must satisfy 0 < x < y")

    agg = (
        df.groupby(sku_col)
        .agg(
            total_revenue=(revenue_col, "sum"),
            mean_demand=(demand_col, "mean"),
            std_demand=(demand_col, "std"),
            n_periods=(period_col, "nunique"),
        )
        .reset_index()
    )

    if (agg["n_periods"] < 2).any():
        bad = agg.loc[agg["n_periods"] < 2, sku_col].tolist()
        raise ValueError(f"SKUs with fewer than 2 periods: {bad}")

    with np.errstate(divide="ignore", invalid="ignore"):
        agg["cv"] = np.where(
            agg["mean_demand"] > 0,
            agg["std_demand"] / agg["mean_demand"],
            np.nan,
        )

    agg = agg.sort_values("total_revenue", ascending=False).reset_index(drop=True)
    total = agg["total_revenue"].sum()
    if total <= 0:
        raise ValueError("Total revenue must be positive to compute ABC")

    agg["cum_share"] = agg["total_revenue"].cumsum() / total
    prev_cum = agg["cum_share"] - (agg["total_revenue"] / total)
    a_cut, b_cut = abc_cutoffs
    agg["abc"] = np.where(
        prev_cum < a_cut, "A",
        np.where(prev_cum < b_cut, "B", "C"),
    )

    x_cut, y_cut = xyz_cutoffs
    agg["xyz"] = np.where(
        agg["cv"].isna(), "Z",
        np.where(agg["cv"] <= x_cut, "X",
                 np.where(agg["cv"] <= y_cut, "Y", "Z")),
    )

    agg["segment"] = agg["abc"] + agg["xyz"]

    return agg[[sku_col, "total_revenue", "mean_demand", "cv", "abc", "xyz", "segment"]]