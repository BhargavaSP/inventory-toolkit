# Safety stock and reorder point

## Safety stock

\[
SS = Z \cdot \sigma_d \cdot \sqrt{L}
\]

- \(Z\): standard normal quantile for the target cycle service level
- \(\sigma_d\): standard deviation of demand per period
- \(L\): lead time in the same periods

```python
from inventory_toolkit import safety_stock

ss = safety_stock(demand_std=20, lead_time=7, service_level=0.95)  # 87.04
```

Assumptions:

- Demand is normal and independent across periods
- Lead time is fixed
- Service level means cycle service level (probability of no stockout per cycle), not fill rate

## Reorder point

\[
ROP = \bar{d} \cdot L + SS
\]

```python
from inventory_toolkit import reorder_point

rop = reorder_point(avg_demand=100, lead_time=7, safety_stock_value=ss)  # 787.04
```

## Errors

- `safety_stock`: negative `demand_std` or `lead_time`, or `service_level` outside (0, 1)
- `reorder_point`: any negative argument

If demand is not normal, compare against [`monte_carlo`](simulation.md).
