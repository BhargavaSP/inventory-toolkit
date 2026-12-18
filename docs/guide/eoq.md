# EOQ

Economic order quantity: the order size that minimizes ordering plus holding cost.

\[
Q^* = \sqrt{\frac{2DS}{H}}
\]

- \(D\): annual demand (units)
- \(S\): cost per order
- \(H\): annual holding cost per unit

```python
from inventory_toolkit import eoq

eoq(annual_demand=12_000, order_cost=50, holding_cost=2.5)  # 692.82
```

## Assumptions

- Constant, known demand
- Fixed order cost, linear holding cost
- Instant replenishment, no stockouts, no quantity discounts

!!! warning
    If demand is lumpy or lead times vary, EOQ is a starting point, not a policy. Pair it with [safety stock](safety.md).

## Errors

- `annual_demand <= 0`, `order_cost < 0`, `holding_cost <= 0` raise `ValueError`

API: [`eoq`](../api/index.md#inventory_toolkit.eoq.eoq)
