"""inventory-toolkit: classical inventory optimization."""

from inventory_toolkit.eoq import eoq
from inventory_toolkit.safety import safety_stock, reorder_point
from inventory_toolkit.segmentation import abc_xyz

__version__ = "0.3.0"

__all__ = ["eoq", "safety_stock", "reorder_point", "abc_xyz"]