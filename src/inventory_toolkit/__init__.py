"""inventory-toolkit: classical inventory optimization."""

from inventory_toolkit.eoq import eoq
from inventory_toolkit.safety import safety_stock, reorder_point
from inventory_toolkit.segmentation import abc_xyz
from inventory_toolkit.simulation import monte_carlo
from inventory_toolkit.forecasting import forecast_segment

__version__ = "0.5.0"

__all__ = [
    "eoq",
    "safety_stock",
    "reorder_point",
    "abc_xyz",
    "monte_carlo",
    "forecast_segment",
]