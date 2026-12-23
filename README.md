# inventory-toolkit

[![PyPI](https://img.shields.io/pypi/v/inventory-toolkit)](https://pypi.org/project/inventory-toolkit/)
[![tests](https://github.com/BhargavaSP/inventory-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/BhargavaSP/inventory-toolkit/actions/workflows/tests.yml)
[![codecov](https://codecov.io/gh/BhargavaSP/inventory-toolkit/graph/badge.svg)](https://codecov.io/gh/BhargavaSP/inventory-toolkit)
[![docs](https://img.shields.io/badge/docs-mkdocs-blue)](https://bhargavasp.github.io/inventory-toolkit/)

Classical inventory optimization in Python. Six focused functions for ABC-XYZ segmentation, EOQ, safety stock, reorder points, Monte Carlo simulation, and segment-aware forecasting.

Built for supply chain analysts, operations engineers, and researchers who need auditable, textbook-correct implementations without the overhead of a full supply chain suite.

## Install

```bash
pip install inventory-toolkit
```

Requires Python 3.10+. Depends on NumPy, SciPy, and Pandas.

## Quickstart

```python
from inventory_toolkit import eoq, safety_stock, reorder_point

# Economic order quantity
q = eoq(annual_demand=12_000, order_cost=50, holding_cost=2.5)
# -> 692.82 units per order

# Safety stock for 95% service level
ss = safety_stock(demand_std=20, lead_time=7, service_level=0.95)
# -> 87.04 units

# Reorder point
rop = reorder_point(avg_demand=100, lead_time=7, safety_stock_value=ss)
# -> 787.04 units
```

## Functions

| Function | Purpose | Module |
|---|---|---|
| `eoq` | Economic order quantity (Wilson formula) | `inventory_toolkit.eoq` |
| `safety_stock` | Z-score based safety stock | `inventory_toolkit.safety` |
| `reorder_point` | Lead-time demand + safety stock | `inventory_toolkit.safety` |
| `abc_xyz` | SKU segmentation by revenue Pareto and demand variability | `inventory_toolkit.segmentation` |
| `monte_carlo` | Lead-time demand simulation with percentiles | `inventory_toolkit.simulation` |
| `forecast_segment` | Segment-aware forecasting (naive / moving average / exponential smoothing) | `inventory_toolkit.forecasting` |

## Usage by function

### `eoq`

```python
from inventory_toolkit import eoq

q = eoq(annual_demand=12_000, order_cost=50, holding_cost=2.5)
```

Classical Wilson formula: Q* = sqrt(2 D S / H).

### `safety_stock` and `reorder_point`

```python
from inventory_toolkit import safety_stock, reorder_point

ss = safety_stock(demand_std=20, lead_time=7, service_level=0.95)
rop = reorder_point(avg_demand=100, lead_time=7, safety_stock_value=ss)
```

Normal-distribution assumption. Service level maps to a Z-score via SciPy.

### `abc_xyz`

```python
import pandas as pd
from inventory_toolkit import abc_xyz

df = pd.DataFrame({
    "sku": ["A", "A", "B", "B"],
    "period": [1, 2, 1, 2],
    "revenue": [1000, 1100, 200, 150],
    "units": [50, 55, 10, 8],
})

segments = abc_xyz(df, "sku", "revenue", "units", "period")
```

Returns one row per SKU with `abc`, `xyz`, and combined `segment` columns. Default cutoffs: ABC at 80%/95% cumulative revenue, XYZ at CV 0.5/1.0.

### `monte_carlo`

```python
from inventory_toolkit import monte_carlo

result = monte_carlo(
    mean_demand=100,
    demand_std=20,
    lead_time=7,
    n_sims=10_000,
    service_levels=[0.95, 0.99],
    seed=42,
)
# result["percentiles"][0.95] -> empirical ROP at 95% service
```

Useful for comparing analytical safety stock against empirical percentiles when demand is not strictly normal.

### `forecast_segment`

```python
from inventory_toolkit import forecast_segment

forecasts = forecast_segment(
    df=history,
    sku_col="sku",
    period_col="period",
    demand_col="demand",
    horizon=4,
    method="auto",          # routes per SKU based on CV
    segment_col="segment",  # or by XYZ letter if provided
)
```

Three methods available: `naive`, `moving_average`, `exponential_smoothing`. In `auto` mode, X segments get moving average, Y get exponential smoothing, Z get naive.

## End-to-end example

See `examples/quickstart.py` for a complete workflow that:

1. Generates synthetic SKU demand history
2. Runs ABC-XYZ segmentation
3. Produces segment-aware forecasts
4. Computes safety stock and reorder points per SKU
5. Validates safety stock against Monte Carlo percentiles

Run it with:

```bash
python examples/quickstart.py
```

## Development

```bash
git clone https://github.com/BhargavaSP/inventory-toolkit.git
cd inventory-toolkit
pip install -e ".[dev]"
pytest -v
```

63 tests covering all functions. Target coverage 80%+.

## License

MIT. See `LICENSE`.

## Citation

If you use this in research, please cite:

```
Bhargava Sriram P. (2027). inventory-toolkit: classical inventory
optimization in Python. https://github.com/BhargavaSP/inventory-toolkit
```