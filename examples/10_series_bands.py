"""Plot a median with two nested bands for each route."""

from pathlib import Path

import numpy as np
from matplotlib.patches import Rectangle

import ryanplot as rp
from ryanplot import charts as C

rp.use()
rng = np.random.default_rng(27)
months = np.arange(1, 25)
routes = [
    ("North", rp.COBALT),
    ("South", rp.EMBER[0]),
    ("East", rp.EMERALD),
    ("West", rp.APRICOT[0]),
    ("Central", rp.PLUM[1]),
]
fig, ax = rp.frame(
    "Time in transit",
    "Travel time in minutes by route and month, 300 trips per route each month",
    size=(8.2, 5.5),
    left=0.08,
    bottom=0.15,
    source="Illustrative data",
)
C._drop(fig, ax, 0.22)
axes = C._grid(fig, ax, 2, 3, sharex=True, sharey=True, wspace=0.1, hspace=0.42)
for k, (name, color) in enumerate(routes):
    ax = axes.flat[k]
    baseline = 30 + 5 * k + np.sin(months / 2 + k) * 4
    times = rng.normal(baseline - (months > 12) * (k + 3), 6, size=(300, len(months)))
    lo95, lo80, median, hi80, hi95 = np.percentile(
        times, [2.5, 10, 50, 90, 97.5], axis=0
    )
    for lo, hi, tint in [(lo95, hi95, 0.16), (lo80, hi80, 0.36)]:
        ax.fill_between(months, lo, hi, color=rp.tint(color, tint), lw=0)
    ax.plot(months, median, color=color, lw=1.7)
    ax.axvline(12.5, color=rp.MUTED, lw=0.8, ls=(0, (2, 2)), zorder=1)
    ax.grid(False, axis="x")
    C._panel(ax, name)
    ax.tick_params(labelleft=k % 3 == 0, labelbottom=k >= 2)

axes.flat[0].set_ylabel("Minutes")
axes.flat[0].set_xlim(1, 24)
axes.flat[0].set_xticks([1, 6, 12, 18, 24])
axes.flat[0].set_ylim(0, 80)
axes.flat[0].set_yticks([0, 20, 40, 60, 80])
# Use the sixth panel as a shared key.
ax = axes.flat[5]
ax.axis("off")
ax.plot([0.06, 0.2], [0.85, 0.85], color=rp.INK, lw=1.7, transform=ax.transAxes)
ax.plot(
    [0.06, 0.2],
    [0.25, 0.25],
    color=rp.MUTED,
    lw=0.8,
    ls=(0, (2, 2)),
    transform=ax.transAxes,
)
for y, tint in [(0.65, 0.36), (0.45, 0.16)]:
    ax.add_patch(
        Rectangle(
            (0.06, y - 0.04),
            0.14,
            0.08,
            color=rp.tint(rp.INK, tint),
            lw=0,
            transform=ax.transAxes,
        )
    )
for y, label in zip(
    [0.85, 0.65, 0.45, 0.25], ["Median", "Middle 80%", "Middle 95%", "New timetable"]
):
    ax.text(
        0.26, y, label, fontsize=9, color=rp.INK, va="center", transform=ax.transAxes
    )

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "10_series_bands.png")
