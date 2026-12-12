"""Economic Order Quantity (EOQ) calculations."""

import math


def eoq(annual_demand: float, order_cost: float, holding_cost: float) -> float:
    """
    Compute the Economic Order Quantity (EOQ).

    EOQ = sqrt((2 * D * S) / H)

    where:
        D = annual demand (units)
        S = cost per order (currency)
        H = annual holding cost per unit (currency)

    Parameters
    ----------
    annual_demand : float
        Annual demand in units. Must be positive.
    order_cost : float
        Fixed cost per order placed. Must be non-negative.
    holding_cost : float
        Annual holding cost per unit. Must be positive.

    Returns
    -------
    float
        The optimal order quantity minimizing total inventory cost.

    Raises
    ------
    ValueError
        If annual_demand <= 0, order_cost < 0, or holding_cost <= 0.

    Examples
    --------
    >>> eoq(annual_demand=1000, order_cost=50, holding_cost=2)
    223.60679774997897
    """
    if annual_demand <= 0:
        raise ValueError("annual_demand must be positive")
    if order_cost < 0:
        raise ValueError("order_cost cannot be negative")
    if holding_cost <= 0:
        raise ValueError("holding_cost must be positive")

    return math.sqrt((2 * annual_demand * order_cost) / holding_cost)
