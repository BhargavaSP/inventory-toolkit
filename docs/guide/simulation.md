# Monte Carlo simulation

Simulates lead-time demand by summing `lead_time` independent draws from Normal(`mean_demand`, `demand_std`), repeated `n_sims` times.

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
result["percentiles"][0.95]  # empirical reorder point at 95% service
```

## Result keys

- `mean_ltd`, `std_ltd`: mean and std of simulated lead-time demand
- `percentiles`: `{service_level: value}`
- `n_sims`, `lead_time_periods`

## Notes

- Fractional `lead_time` is rounded up to whole periods
- Default service levels: 0.50, 0.90, 0.95, 0.99
- Set `seed` for reproducible results
- With normal demand the percentiles converge to the analytical ROP; the function earns its keep as a sanity check, and as a base for swapping in other distributions
