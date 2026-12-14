# Examples

Runnable scripts showing inventory-toolkit in use.

## quickstart.py

End-to-end workflow: synthetic data → ABC-XYZ segmentation → segment-aware forecasts → per-SKU reorder policies → Monte Carlo validation.

```bash
python examples/quickstart.py
```

Expected output: segmentation table, forecast grid, policy table, and a Monte Carlo validation block that compares analytical and empirical reorder points.