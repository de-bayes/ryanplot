"""Use a color ramp to distinguish settings and a reference line for chance."""

from pathlib import Path

import numpy as np

import ryanplot as rp

rp.use()
hops = np.arange(1, 11)
months = [1, 3, 6, 12, 24]
mid = [2.0, 3.1, 4.2, 5.2, 5.6]  # hop count where each line is halfway down
rng = np.random.default_rng(4)
COLS = [rp.LAGOON[s] for s in (300, 500, 700, 800, 900)]
CHANCE = 20

fig, ax = rp.frame(
    "Tracing a shipment",
    "Accuracy by stops and months of training data, five possible origins",
    size=(6.4, 4.8),
    legend_rows=1,
    source="Illustrative data",
)
rp.legend(
    fig, [(f"{m} month{'s' if m > 1 else ''}", c, "dot") for m, c in zip(months, COLS)]
)
for m, c in zip(mid, COLS):
    y = 0.2 + 0.74 / (1 + np.exp(1.6 * (hops - m))) + rng.normal(0, 0.012, hops.size)
    y = np.clip(y, 0.16, 0.96) * 100
    err = 2 + 6 * np.exp(-((hops - m) ** 2) / 3)  # widest where the line falls fastest
    ax.errorbar(
        hops,
        y,
        yerr=[err, np.minimum(err, 100 - y)],
        fmt="none",
        ecolor=c,
        elinewidth=0.8,
        alpha=0.5,
        zorder=2,
    )
    ax.plot(hops, y, color=c, lw=1.6, zorder=3)
    ax.plot(hops, y, "o", ms=6, color=c, mec=rp.BRIGHT_EDGE, mew=0.5, zorder=4)
ax.set_xlim(0.5, 10.5)
ax.set_xticks(hops)
ax.set_ylim(0, 100)
ax.set_yticks([0, 25, 50, 75, 100])
rp.pct(ax)
rp.refline(ax, CHANCE, "Guessing (20%)", x=0.6, color=rp.MUTED)
ax.set_xlabel("Stops from origin to destination")
ax.set_ylabel("Traced correctly")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "28_ladder_lines.png")
