"""Segment-aware demand forecasting."""

from __future__ import annotations

import numpy as np
import pandas as pd


def _naive(series: np.ndarray, horizon: int) -> np.ndarray:
    """Repeat the last observed value."""
    return np.full(horizon, series[-1])


def _moving_average(series: np.ndarray, horizon: int, window: int) -> np.ndarray:
    """Forecast as the mean of the last `window` observations, repeated."""
    w = min(window, len(series))
    return np.full(horizon, series[-w:].mean())


def _exponential_smoothing(
    series: np.ndarray, horizon: int, alpha: float
) -> np.ndarray:
    """Single exponential smoothing. Flat forecast = last level."""
    level = series[0]
    for x in series[1:]:
        level = alpha * x + (1 - alpha) * level
    return np.full(horizon, level)


def _choose_method(cv: float, segment: str | None) -> str:
    """Route to a method based on XYZ segment letter or CV."""
    if segment is not None:
        letter = segment[-1].upper() if isinstance(segment, str) else "Z"
        if letter == "X":
            return "moving_average"
        if letter == "Y":
            return "exponential_smoothing"
        return "naive"
    # Fall back to CV
    if np.isnan(cv) or cv > 1.0:
        return "naive"
    if cv <= 0.5:
        return "moving_average"
    return "exponential_smoothing"


def forecast_segment(
    df: pd.DataFrame,
    sku_col: str,
    period_col: str,
    demand_col: str,
    horizon: int = 4,
    method: str = "auto",
    segment_col: str | None = None,
    ma_window: int = 4,
    alpha: float = 0.3,
) -> pd.DataFrame:
    """Produce per-SKU, per-period forecasts.

    Parameters
    ----------
    df : pd.DataFrame
        Long-format history: one row per (SKU, period).
    sku_col, period_col, demand_col : str
        Column names.
    horizon : int, default 4
        Number of future periods to forecast.
    method : str, default 'auto'
        One of {'naive', 'moving_average', 'exponential_smoothing', 'auto'}.
        'auto' routes per SKU using segment_col (if present) or CV.
    segment_col : str | None
        Column holding XYZ (or ABCXYZ) segment per SKU. Only used when
        method='auto'. The last character is treated as the XYZ letter.
    ma_window : int, default 4
        Window for moving_average method.
    alpha : float, default 0.3
        Smoothing factor for exponential_smoothing. Must be in (0, 1).

    Returns
    -------
    pd.DataFrame
        Long-format: [sku_col, period_col, 'forecast', 'method'].
        Periods are integers 1..horizon (periods ahead).
    """
    valid_methods = {"naive", "moving_average", "exponential_smoothing", "auto"}
    if method not in valid_methods:
        raise ValueError(f"method must be one of {valid_methods}; got {method}")

    required = {sku_col, period_col, demand_col}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if horizon < 1:
        raise ValueError("horizon must be >= 1")

    if not (0 < alpha < 1):
        raise ValueError("alpha must be in (0, 1)")

    if ma_window < 1:
        raise ValueError("ma_window must be >= 1")

    if df.empty:
        raise ValueError("Input DataFrame is empty")

    if segment_col is not None and segment_col not in df.columns:
        raise ValueError(f"segment_col '{segment_col}' not in DataFrame")

    rows = []
    for sku, g in df.sort_values(period_col).groupby(sku_col):
        series = g[demand_col].to_numpy(dtype=float)
        if len(series) < 2:
            raise ValueError(f"SKU '{sku}' has fewer than 2 observations")

        if method == "auto":
            if segment_col is not None:
                seg = g[segment_col].iloc[0]
            else:
                seg = None
            mean = series.mean()
            cv = series.std(ddof=1) / mean if mean > 0 else np.nan
            chosen = _choose_method(cv, seg)
        else:
            chosen = method

        if chosen == "naive":
            fc = _naive(series, horizon)
        elif chosen == "moving_average":
            fc = _moving_average(series, horizon, ma_window)
        elif chosen == "exponential_smoothing":
            fc = _exponential_smoothing(series, horizon, alpha)
        else:
            raise ValueError(f"Unknown method '{chosen}'")

        for h in range(1, horizon + 1):
            rows.append({
                sku_col: sku,
                period_col: h,
                "forecast": float(fc[h - 1]),
                "method": chosen,
            })

    return pd.DataFrame(rows)