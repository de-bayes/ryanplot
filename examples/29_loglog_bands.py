"""Compare rates spanning several orders of magnitude on two log axes."""

from pathlib import Path

import numpy as np

import ryanplot as rp

rp.use()
rng = np.random.default_rng(11)
SERIES = [  # name, colour, marker, first and last votes counted, start and end error rate
    ("Large state desk", rp.OBS["coral"], "D", 150, 15000, 0.003, 0.00015),
    ("Small state desk", rp.OBS["purple"], "^", 150, 30000, 0.015, 0.0001),
    ("Leader so far", rp.OBS["pink"], "h", 12, 15000, 0.25, 0.00008),
    ("Ours", rp.LAGOON[500], "o", 130, 14000, 0.008, 0.0001),
    ("Polling average", rp.OBS["gold"], "p", 150, 45000, 0.025, 0.002),
]

fig, ax = rp.frame(
    "Error rates as votes come in",
    "Share of races called incorrectly by vote count at the time of the call",
    size=(6.4, 4.9),
    legend_rows=2,
    source="Illustrative data",
)
rp.legend(fig, [(n, c, m) for n, c, m, *_ in SERIES[:3]])
rp.legend(fig, [(n, c, m) for n, c, m, *_ in SERIES[3:]], row=1)
for name, c, m, x0, x1, y0, y1 in SERIES:
    n = 9 if x0 > 100 else 16
    x = np.geomspace(x0, x1, n)
    y = np.exp(
        np.interp(np.log(x), [np.log(x0), np.log(x1)], [np.log(y0), np.log(y1)])
        + rng.normal(0, 0.18, n)
    )
    w = np.linspace(0.25, 1.1, n)  # bands widen as fewer races reach that count
    ax.fill_between(
        x, y * np.exp(-w), y * np.exp(w), color=c, alpha=0.1, lw=0, zorder=1
    )
    top = 6 if name == "Ours" else 0
    ax.plot(x, y, color=c, lw=2.2 if top else 1.4, zorder=3 + top)
    ax.plot(x, y, m, ms=5.5, color=c, mec=rp.BRIGHT_EDGE, mew=0.5, zorder=4 + top)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlim(10, 50000)
ax.set_ylim(1e-5, 1)
ax.set_xticks([10, 100, 1000, 10000, 50000], ["10", "100", "1K", "10K", "50K"])
ax.set_yticks(
    [1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1], ["0.001%", "0.01%", "0.1%", "1%", "10%", "100%"]
)
ax.minorticks_off()
ax.set_xlabel("Votes counted at the call (log scale)")
ax.set_ylabel("Calls that flipped (log scale)")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "29_loglog_bands.png")
