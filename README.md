# inventory-toolkit

A Python library for classical inventory optimization — ABC-XYZ segmentation, EOQ, safety stock, Monte Carlo simulation.

## Install

```bash
pip install inventory-toolkit
```

## Quick Start

```python
from inventory_toolkit import eoq

optimal_order = eoq(annual_demand=1000, order_cost=50, holding_cost=2)
print(f"EOQ: {optimal_order:.1f} units")
```

## Author

Bhargava Sriram P — BITS Pilani Hyderabad
