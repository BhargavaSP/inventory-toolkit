# Forecasting

Per-SKU forecasts with a method chosen by segment.

```python
from inventory_toolkit import forecast_segment

forecasts = forecast_segment(
    df=history,
    sku_col="sku",
    period_col="period",
    demand_col="demand",
    horizon=4,
    method="auto",
    segment_col="segment",
)
```

## Methods

| Method | Behavior |
|---|---|
| `naive` | Repeat the last observation |
| `moving_average` | Mean of the last `ma_window` periods (default 4) |
| `exponential_smoothing` | Simple exponential smoothing with `alpha` (default 0.3) |

## Auto routing

- With `segment_col`: last character of the segment is the XYZ letter. X → moving average, Y → exponential smoothing, Z → naive
- Without it: routes on CV. ≤ 0.5 → moving average, ≤ 1.0 → exponential smoothing, otherwise naive

## Output

Long format: `sku`, `period` (1..`horizon`, periods ahead), `forecast`, `method`.

!!! note
    Forecasts are flat across the horizon. None of the three methods model trend or seasonality.

## Errors

- Unknown method, missing columns, empty input, `horizon < 1`, `alpha` outside (0, 1), `ma_window < 1`
- Any SKU with fewer than 2 observations
