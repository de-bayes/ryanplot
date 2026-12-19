"""Stack four weeks of Boston Harbor water levels as one row per day (an actogram)."""

import csv
from pathlib import Path

import numpy as np

import ryanplot as rp

HERE = Path(__file__).resolve().parent
# NOAA CO-OPS station 8443970, verified six-minute water levels above mean lower low water, in Eastern Standard Time.
rows = list(csv.DictReader(open(HERE / "data" / "boston_water_level_2026_11.csv")))
level = np.array([float(r["level_m"]) for r in rows])
per_day = 24 * 10
days = len(level) // per_day
assert days == 28 and len(level) == days * per_day

rp.use()
thresholds = [(3.0, rp.INDIGO[200]), (3.5, rp.OBS["coral"])]
fig, ax = rp.frame(
    "Four weeks of high water in Boston",
    "Times the harbor stood at least 3 or 3.5 meters above low water, November 2026",
    size=(6.4, 5.0),
    left=0.142,
    right=0.945,
    legend_rows=1,
    source="NOAA Tides and Currents, Boston station 8443970, six-minute verified water levels",
)
rp.legend(fig, [(f"At least {depth:g} m", color, "box") for depth, color in thresholds])
hours = np.arange(per_day + 1) / 10
for i, water in enumerate(level.reshape(days, per_day)):
    for depth, color in thresholds:
        # Each run of readings at or above the depth becomes one bar.
        changes = np.diff(np.r_[False, water >= depth, False].astype(int))
        starts, ends = np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)
        ax.hlines(np.full(len(starts), i + 1), hours[starts], hours[ends], color=color, lw=5.2)

ax.set_xticks([0, 6, 12, 18, 24], ["Midnight", "6 a.m.", "Noon", "6 p.m.", "Midnight"])
ax.set_yticks([1, 8, 15, 22, 28], ["Nov 1", "8", "15", "22", "28"])
ax.set(xlim=(0, 24), ylim=(days + 1, 0))
ax.grid(False)
ax.xaxis.grid(True)
ax.spines["bottom"].set_visible(False)

rp.save(fig, HERE.parent / "out" / "46_tide_actogram.png")
