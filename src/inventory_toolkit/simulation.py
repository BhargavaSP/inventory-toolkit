"""Monte Carlo simulation for lead-time demand."""

from __future__ import annotations

import numpy as np


def monte_carlo(
    mean_demand: float,
    demand_std: float,
    lead_time: float,
    n_sims: int = 10_000,
    service_levels: list[float] | None = None,
    seed: int | None = None,
) -> dict:
    """Simulate lead-time demand and return distribution statistics.

    Each simulation draws `lead_time` independent daily demand samples
    from Normal(mean_demand, demand_std) and sums them.

    Parameters
    ----------
    mean_demand : float
        Mean of daily demand distribution. Must be non-negative.
    demand_std : float
        Standard deviation of daily demand. Must be non-negative.
    lead_time : float
        Number of periods in lead time. Must be positive. Fractional
        values are rounded up to the next integer for the simulation.
    n_sims : int, default 10000
        Number of Monte Carlo iterations. Must be positive.
    service_levels : list[float] | None
        Service levels in (0, 1) to report percentiles for. Defaults
        to [0.50, 0.90, 0.95, 0.99].
    seed : int | None
        Seed for the NumPy random generator. None = non-deterministic.

    Returns
    -------
    dict
        {
            "mean_ltd": float,          # mean of simulated LTD
            "std_ltd": float,           # std of simulated LTD
            "percentiles": {
                0.50: float,
                0.90: float,
                ...
            },
            "n_sims": int,
            "lead_time_periods": int,
        }

    Raises
    ------
    ValueError
        On any invalid input.
    """
    if mean_demand < 0:
        raise ValueError("mean_demand must be non-negative")
    if demand_std < 0:
        raise ValueError("demand_std must be non-negative")
    if lead_time <= 0:
        raise ValueError("lead_time must be positive")
    if n_sims <= 0:
        raise ValueError("n_sims must be positive")

    if service_levels is None:
        service_levels = [0.50, 0.90, 0.95, 0.99]

    for sl in service_levels:
        if not (0 < sl < 1):
            raise ValueError(f"service_levels must be in (0, 1); got {sl}")

    lead_time_periods = int(np.ceil(lead_time))
    rng = np.random.default_rng(seed)

    # Shape: (n_sims, lead_time_periods)
    daily = rng.normal(mean_demand, demand_std, size=(n_sims, lead_time_periods))
    # Clip to zero — negative demand is nonsensical
    daily = np.clip(daily, 0, None)
    ltd = daily.sum(axis=1)

    percentiles = {
        sl: float(np.percentile(ltd, sl * 100)) for sl in service_levels
    }

    return {
        "mean_ltd": float(ltd.mean()),
        "std_ltd": float(ltd.std(ddof=1)),
        "percentiles": percentiles,
        "n_sims": n_sims,
        "lead_time_periods": lead_time_periods,
    }