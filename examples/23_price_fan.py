"""Rotate price labels to follow their fitted lines."""

from pathlib import Path

import numpy as np

import ryanplot as rp
from ryanplot import charts as C

rp.use()
rng = np.random.default_rng(23)


# (name, x per year, start date, start price $/M tokens, release dates of each new cheapest model)
BARS = [
    (
        "General knowledge, 60%",
        9,
        2023.0,
        2.2,
        [2023.0, 2023.4, 2023.85, 2024.3, 2024.6, 2024.95],
    ),
    (
        "General knowledge, 80%",
        40,
        2023.25,
        45,
        [2023.25, 2023.7, 2024.05, 2024.4, 2024.75, 2025.05],
    ),
    ("Science, 60%", 200, 2023.75, 60, [2023.75, 2023.92, 2024.54, 2024.72, 2025.0]),
    ("Science, 80%", 900, 2024.4, 12, [2024.4, 2024.45, 2025.04, 2025.1]),
]
COLS = [rp.OBS["blue"], rp.OBS["coral"], rp.OBS["gold"], rp.OBS["purple"]]

fig, ax = rp.frame(
    "Prices by benchmark threshold",
    "Cheapest model above each threshold, dollars per million tokens (log scale)",
    size=(6.4, 4.9),
    legend_rows=2,
    source="Illustrative data",
)
C.key(fig, [(n, c, "lm:o") for (n, *_), c in zip(BARS, COLS)])
# Limits first, so the label angles below are measured on the final axes.
ax.set_yscale("log")
ax.minorticks_off()
ax.set_ylim(0.01, 100)
ax.set_yticks([0.01, 0.1, 1, 10, 100], ["$0.01", "$0.10", "$1", "$10", "$100"])
ax.set_xlim(2022.875, 2025.375)
ax.set_xticks(
    [2023, 2023.5, 2024, 2024.5, 2025],
    ["Jan 2023", "Jul 2023", "Jan 2024", "Jul 2024", "Jan 2025"],
)
ax.grid(False, axis="x")  # lines take horizontal hairlines only
ax.set_ylabel("Price per million tokens")
# Where each rate label sits on its line (a date between two dots), clear of the dots and the other lines.
AT = [2023.62, 2023.88, 2024.23, 2024.745]
for (name, rate, t0, p0, ts), c, at in zip(BARS, COLS, AT):
    ts = np.array(ts)
    b = -np.log10(rate)
    line = np.log10(p0) + b * (ts - t0)
    y = 10 ** (line + rng.normal(0, 0.05, ts.size))
    k, a = np.polyfit(ts, np.log10(y), 1)
    fitted = 10**-k  # the rate the label prints
    xf = np.array([ts[0] - 0.05, ts[-1] + 0.05])
    ax.plot(xf, 10 ** (a + k * xf), color=c, lw=2, solid_capstyle="round", zorder=3)
    ax.plot(ts, y, "o", ms=5.6, color=c, mec=rp.BRIGHT_EDGE, mew=0.5, zorder=4)
    # The rate sits on its line, turned to the line's angle, in a white box that cuts the line.
    xl = at
    yl = 10 ** (a + k * xl)
    p = ax.transData.transform(
        [(xf[0], 10 ** (a + k * xf[0])), (xf[1], 10 ** (a + k * xf[1]))]
    )
    ang = np.degrees(np.arctan2(*(p[1] - p[0])[::-1]))
    ax.text(
        xl,
        yl,
        f"÷{fitted:.0f}/yr",
        rotation=ang,
        rotation_mode="anchor",
        ha="center",
        va="center",
        fontsize=9,
        color=rp.INK,
        fontweight="bold",
        zorder=5,
        bbox={
            "boxstyle": "round,pad=0.18,rounding_size=0.6",
            "fc": rp.WHITE,
            "ec": "none",
        },
    )

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "23_price_fan.png")
