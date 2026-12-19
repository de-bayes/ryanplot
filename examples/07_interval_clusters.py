"""Group a sequence of monthly intervals by task length."""

from pathlib import Path

import numpy as np

import ryanplot as rp
from ryanplot import charts as C

rp.use()
rng = np.random.default_rng(3)
cats = ["<15m", "15-30m", "30m-1h", "1-2h", "2-4h", "4-8h", "8h+"]
months = ["Mar", "Apr", "May", "Jun", "Jul", "Aug"]
base = np.array([0.80, 0.71, 0.60, 0.50, 0.38, 0.28, 0.19])
mid = base[:, None] + np.linspace(0, 0.08, 6)[None, :] + rng.normal(0, 0.008, (7, 6))
half = 0.07 + 0.01 * rng.random((7, 6))
fig, ax = C.interval_clusters(
    cats,
    months,
    mid,
    mid - half,
    mid + half,
    "Success by task length",
    "Success rate by how long the task takes a person",
    xlabel="Time a person needs",
    source="Illustrative data",
)

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "07_interval_clusters.png")
