"""Trace a delivery frontier and mark the current schedule."""

from pathlib import Path

import numpy as np

import ryanplot as rp
from ryanplot import charts as C

rp.use()
drivers = np.arange(2, 21, 2)
panels = []
for name, capacity in [("Weekdays", 280), ("Weekends", 220)]:
    panels.append(
        {
            "name": name,
            "series": {
                "Fixed routes": (drivers, capacity * (1 - np.exp(-drivers / 10))),
                "Flexible routes": (drivers, capacity * (1 - np.exp(-drivers / 6))),
            },
        }
    )

fig, axes = C.small_multiples(
    panels,
    "Delivery capacity",
    "Daily deliveries possible at each staffing level",
    xlabel="Drivers per shift",
    colors=[rp.GRAY, rp.COBALT],
    ylim=(0, 300),
    ncols=2,
    source="Illustrative data",
)
for ax, deliveries in zip(axes.flat, [114, 90]):
    ax.plot(10, deliveries, "o", ms=7.5, color=rp.RED, mec=rp.WHITE, zorder=5)
    rp.tag(
        ax,
        10,
        deliveries,
        "Current",
        dx=8,
        dy=0,
        ha="left",
        va="center",
        color=rp.shade(rp.RED, 0.2),
    )
    ax.grid(False, axis="x")
    ax.set_xlim(0, 22)
    ax.set_xticks([0, 5, 10, 15, 20])
axes.flat[0].set_ylabel("Deliveries")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "08_frontier.png")
