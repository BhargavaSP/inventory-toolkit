# inventory-toolkit

Classical inventory optimization in Python. Six functions, textbook formulas, no hidden state.

```bash
pip install inventory-toolkit
```

| Function | Purpose |
|---|---|
| [`eoq`](guide/eoq.md) | Economic order quantity (Wilson formula) |
| [`safety_stock`](guide/safety.md) | Z-score safety stock |
| [`reorder_point`](guide/safety.md#reorder-point) | Lead-time demand + safety stock |
| [`abc_xyz`](guide/segmentation.md) | SKU segmentation by revenue and demand variability |
| [`monte_carlo`](guide/simulation.md) | Simulated lead-time demand with percentiles |
| [`forecast_segment`](guide/forecasting.md) | Segment-aware forecasting |

## Who it's for

- Supply chain analysts who want auditable formulas, not a black box
- Operations engineers who need a quick policy calculation
- Students and researchers checking textbook results

## Scope

- In: single-item, single-echelon, normal-demand calculations
- Out: multi-echelon, stochastic lead times, optimization solvers, ML forecasting

Start with [Getting started](getting-started.md), or jump to the [API reference](api/index.md).
