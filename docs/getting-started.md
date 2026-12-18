# Getting started

## Install

```bash
pip install inventory-toolkit
```

- Python 3.10+
- Depends on NumPy, SciPy, pandas

## Single-item policy

```python
from inventory_toolkit import eoq, safety_stock, reorder_point

q = eoq(annual_demand=12_000, order_cost=50, holding_cost=2.5)
ss = safety_stock(demand_std=20, lead_time=7, service_level=0.95)
rop = reorder_point(avg_demand=100, lead_time=7, safety_stock_value=ss)
```

| Quantity | Value |
|---|---|
| Order quantity | 692.82 |
| Safety stock | 87.04 |
| Reorder point | 787.04 |

## Portfolio workflow

The full pipeline is in [`examples/quickstart.py`](https://github.com/BhargavaSP/inventory-toolkit/blob/main/examples/quickstart.py):

1. Generate synthetic SKU demand history
2. Segment SKUs with `abc_xyz`
3. Forecast per segment with `forecast_segment`
4. Compute safety stock and reorder points per SKU
5. Check safety stock against `monte_carlo` percentiles

```bash
python examples/quickstart.py
```

## Conventions

- Time units are yours, but `demand_std`, `avg_demand`, and `lead_time` must share one unit (all days, or all weeks)
- Invalid inputs raise `ValueError` with the offending argument named
- DataFrame functions take column names as arguments; no fixed schema
