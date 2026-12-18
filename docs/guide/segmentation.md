# ABC-XYZ segmentation

Two axes per SKU:

- **ABC**: revenue Pareto. A = top share of revenue, C = tail
- **XYZ**: demand variability via coefficient of variation (CV = std / mean)

```python
import pandas as pd
from inventory_toolkit import abc_xyz

df = pd.DataFrame({
    "sku": ["A", "A", "B", "B"],
    "period": [1, 2, 1, 2],
    "revenue": [1000, 1100, 200, 150],
    "units": [50, 55, 10, 8],
})

abc_xyz(df, "sku", "revenue", "units", "period")
```

## Output

One row per SKU: `total_revenue`, `mean_demand`, `cv`, `abc`, `xyz`, `segment` (for example `AX`), sorted by revenue descending.

## Cutoffs

| Argument | Default | Meaning |
|---|---|---|
| `abc_cutoffs` | `(0.80, 0.95)` | A while cumulative revenue share before the SKU is under 80%; B under 95%; C after |
| `xyz_cutoffs` | `(0.50, 1.00)` | X: CV ≤ 0.5; Y: CV ≤ 1.0; Z above |

- A SKU is classed by the cumulative share *before* it is added, so the SKU that crosses a cutoff stays in the higher class
- SKUs with undefined CV (zero mean demand) go to Z

## Errors

- Missing columns, empty input, or invalid cutoffs
- Any SKU with fewer than 2 distinct periods
- Total revenue ≤ 0
