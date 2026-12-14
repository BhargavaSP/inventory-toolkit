"""Safety stock and reorder point calculations."""

import math
from scipy.stats import norm


def safety_stock(demand_std: float, lead_time: float, service_level: float = 0.95) -> float:
    """
    Compute safety stock using the normal-distribution service level approach.

    SS = Z × σ_demand × sqrt(lead_time)

    where Z is the standard normal quantile corresponding to the target service level.

    Parameters
    ----------
    demand_std : float
        Standard deviation of demand per unit time period. Must be non-negative.
    lead_time : float
        Lead time in the same time units as demand_std. Must be non-negative.
    service_level : float, optional
        Target cycle service level between 0 and 1 (default 0.95).

    Returns
    -------
    float
        Safety stock quantity.

    Raises
    ------
    ValueError
        If demand_std < 0, lead_time < 0, or service_level not in (0, 1).

    Examples
    --------
    >>> safety_stock(demand_std=50, lead_time=9, service_level=0.95)
    246.72824017307608
    """
    if demand_std < 0:
        raise ValueError("demand_std cannot be negative")
    if lead_time < 0:
        raise ValueError("lead_time cannot be negative")
    if not 0 < service_level < 1:
        raise ValueError("service_level must be between 0 and 1 exclusive")

    z = norm.ppf(service_level)
    return z * demand_std * math.sqrt(lead_time)


def reorder_point(avg_demand: float, lead_time: float, safety_stock_value: float = 0.0) -> float:
    """
    Compute the reorder point (ROP) for an inventory policy.

    ROP = (average demand per period × lead time) + safety stock

    Parameters
    ----------
    avg_demand : float
        Average demand per unit time period. Must be non-negative.
    lead_time : float
        Lead time in the same time units as avg_demand. Must be non-negative.
    safety_stock_value : float, optional
        Safety stock buffer, typically from safety_stock(). Default 0.

    Returns
    -------
    float
        Quantity at which to place a new order.

    Raises
    ------
    ValueError
        If avg_demand < 0, lead_time < 0, or safety_stock_value < 0.

    Examples
    --------
    >>> reorder_point(avg_demand=100, lead_time=7, safety_stock_value=50)
    750.0
    """
    if avg_demand < 0:
        raise ValueError("avg_demand cannot be negative")
    if lead_time < 0:
        raise ValueError("lead_time cannot be negative")
    if safety_stock_value < 0:
        raise ValueError("safety_stock_value cannot be negative")

    return (avg_demand * lead_time) + safety_stock_value
