"""End-to-end workflow using all 6 inventory-toolkit functions.

Scenario: a mid-size distributor with 5 SKUs across 12 periods.
Goal: segment the portfolio, forecast the next quarter, and set
      reorder points, then validate against Monte Carlo.

Run:  python examples/quickstart.py
"""

import numpy as np
import pandas as pd

from inventory_toolkit import (
    abc_xyz,
    eoq,
    forecast_segment,
    monte_carlo,
    reorder_point,
    safety_stock,
)


def build_synthetic_history(seed: int = 42) -> pd.DataFrame:
    """5 SKUs, 12 periods. Mix of revenue tiers and variability."""
    rng = np.random.default_rng(seed)
    specs = {
        "SKU_001": {"mean": 500, "std": 30,  "price": 100},  # high rev, stable
        "SKU_002": {"mean": 400, "std": 120, "price": 80},   # high rev, variable
        "SKU_003": {"mean": 150, "std": 20,  "price": 50},   # mid rev, stable
        "SKU_004": {"mean": 80,  "std": 60,  "price": 30},   # low rev, erratic
        "SKU_005": {"mean": 50,  "std": 10,  "price": 25},   # low rev, stable
    }
    rows = []
    for sku, s in specs.items():
        for p in range(12):
            demand = max(0, int(rng.normal(s["mean"], s["std"])))
            rows.append({
                "sku": sku,
                "period": p,
                "units": demand,
                "revenue": demand * s["price"],
            })
    return pd.DataFrame(rows)


def main():
    print("=" * 70)
    print("inventory-toolkit end-to-end demo")
    print("=" * 70)

    # 1. Build history
    history = build_synthetic_history()
    print(f"\n[1] Generated {history['sku'].nunique()} SKUs x "
          f"{history['period'].nunique()} periods = {len(history)} rows\n")

    # 2. ABC-XYZ segmentation
    print("[2] ABC-XYZ segmentation")
    print("-" * 70)
    segments = abc_xyz(history, "sku", "revenue", "units", "period")
    print(segments.to_string(index=False))
    print()

    # 3. Merge segment back onto history for forecasting
    history = history.merge(
        segments[["sku", "segment"]], on="sku", how="left"
    )

    # 4. Segment-aware forecasts, 4 periods ahead
    print("[3] Forecasts for next 4 periods (auto method routing)")
    print("-" * 70)
    forecasts = forecast_segment(
        history,
        sku_col="sku",
        period_col="period",
        demand_col="units",
        horizon=4,
        method="auto",
        segment_col="segment",
    )
    pivot = forecasts.pivot(index="sku", columns="period", values="forecast")
    pivot.columns = [f"T+{p}" for p in pivot.columns]
    methods_used = forecasts.groupby("sku")["method"].first()
    pivot["method"] = methods_used
    print(pivot.round(1).to_string())
    print()

    # 5. Per-SKU safety stock, reorder point, EOQ
    print("[4] Reorder policy per SKU (95% service, lead time = 7 days)")
    print("-" * 70)
    policy_rows = []
    for sku in segments["sku"]:
        sku_data = history[history["sku"] == sku]["units"]
        avg_demand = sku_data.mean()
        demand_std = sku_data.std(ddof=1)

        ss = safety_stock(demand_std=demand_std, lead_time=7, service_level=0.95)
        rop = reorder_point(avg_demand=avg_demand, lead_time=7, safety_stock_value=ss)

        # Annualize for EOQ (12 periods -> annual)
        annual_demand = sku_data.sum()
        q = eoq(annual_demand=annual_demand, order_cost=50, holding_cost=2.5)

        policy_rows.append({
            "sku": sku,
            "avg_daily_demand": round(avg_demand, 1),
            "demand_std": round(demand_std, 1),
            "safety_stock": round(ss, 1),
            "reorder_point": round(rop, 1),
            "eoq": round(q, 1),
        })
    policy = pd.DataFrame(policy_rows)
    print(policy.to_string(index=False))
    print()

    # 6. Monte Carlo validation for top SKU
    print("[5] Monte Carlo validation for SKU_001 (10,000 sims)")
    print("-" * 70)
    sku_data = history[history["sku"] == "SKU_001"]["units"]
    mc = monte_carlo(
        mean_demand=sku_data.mean(),
        demand_std=sku_data.std(ddof=1),
        lead_time=7,
        n_sims=10_000,
        service_levels=[0.90, 0.95, 0.99],
        seed=42,
    )
    print(f"Mean lead-time demand : {mc['mean_ltd']:.1f}")
    print(f"Std lead-time demand  : {mc['std_ltd']:.1f}")
    for sl, pct in mc["percentiles"].items():
        print(f"  Empirical ROP @ {int(sl*100)}% service: {pct:.1f}")

    analytical_rop = policy[policy["sku"] == "SKU_001"]["reorder_point"].iloc[0]
    print(f"\nAnalytical ROP @ 95% service : {analytical_rop:.1f}")
    print(f"Empirical  ROP @ 95% service : {mc['percentiles'][0.95]:.1f}")
    gap_pct = abs(analytical_rop - mc['percentiles'][0.95]) / analytical_rop * 100
    print(f"Gap                          : {gap_pct:.1f}%")

    print("\n" + "=" * 70)
    print("Demo complete.")
    print("=" * 70)


if __name__ == "__main__":
    main()