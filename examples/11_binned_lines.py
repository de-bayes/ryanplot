"""Group trips into distance bins and compare modes across two panels."""

from pathlib import Path

import numpy as np

import ryanplot as rp

rp.use()
rng = np.random.default_rng(32)
modes = [
    ("Rail", rp.COBALT, "o"),
    ("Bus", rp.EMERALD, "s"),
    ("Car", rp.NEUTRAL[3], "D"),
]
fig, axes = rp.frame(
    "On-time arrivals",
    "Share of trips arriving by the scheduled time, by distance",
    size=(6.4, 4.4),
    ncols=2,
    legend_rows=1,
    wspace=0.38,
    bottom=0.2,
    source="Illustrative data",
)
rp.legend(fig, [(mode, color, "line") for mode, color, _ in modes])
for ax, period, delay in zip(axes, ["Rush hour", "Off-peak"], [0.14, 0]):
    for i, (_, color, marker) in enumerate(modes):
        distance = rng.uniform(0, 50, size=5000)
        chance = 0.97 - 0.1 * i - delay - distance * (0.003 + 0.002 * i)
        on_time = rng.random(distance.size) < chance
        bins = (distance // 5).astype(int)
        counts = np.bincount(bins)
        x = np.bincount(bins, weights=distance) / counts
        y = np.bincount(bins, weights=on_time) / counts
        ax.plot(
            x,
            y,
            color=color,
            lw=2,
            marker=marker,
            ms=5.5,
            mec="white",
            mew=0.9,
            zorder=3,
        )
    ax.set_title(period, fontsize=10.5, color=rp.INK, loc="center", pad=12)
    ax.set_xlim(0, 50)
    ax.set_xticks([0, 10, 20, 30, 40, 50])
    ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.axhline(0.5, color=rp.INK, lw=0.9, ls=(0, (3, 3)), zorder=2)
    ax.set_xlabel("Distance (km)")
    p = ax.get_position()
    ax.set_position([p.x0, p.y0, p.width, p.height - 0.05])
axes[0].set_ylabel("On time")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "11_binned_lines.png")
