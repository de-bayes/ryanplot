"""Connect hourly water readings with arrows to show their order in a scatterplot."""

from pathlib import Path

import numpy as np

import ryanplot as rp

rp.use()
kitchen = np.array([20, 12, 10, 8, 10, 14, 12, 11])
garden = np.array([30, 54, 40, 58, 45, 20, 66, 17])
hours = np.arange(1, len(kitchen) + 1)

fig, ax = rp.frame(
    "Kitchen and garden water use",
    "Arrows connect consecutive hours, with both readings in liters",
    size=(6.4, 3.9),
    left=0.14,
    right=0.95,
    bottom=0.23,
    source="Illustrative data",
)
ax.set_xlim(6, 22)
ax.set_xticks(np.arange(6, 23, 2))
ax.set_ylim(0, 80)
ax.set_yticks(np.arange(0, 81, 20))
ax.set_xlabel("Kitchen (liters)")
ax.set_ylabel("Garden (liters)")
ax.grid(axis="x")

# Curve the arrows around nearby hours, keeping the dots at the measured pairs.
for i, radius in enumerate((0, -0.20, -0.24, -0.24, -0.08, 0.20, 0.18), start=1):
    ax.annotate(
        "",
        (kitchen[i], garden[i]),
        (kitchen[i - 1], garden[i - 1]),
        arrowprops={
            "arrowstyle": "-|>",
            "shrinkA": 4,
            "shrinkB": 5,
            "connectionstyle": f"arc3,rad={radius}",
            "lw": 1.2,
            "color": rp.LAGOON[300],
            "mutation_scale": 9,
        },
    )
ax.scatter(
    kitchen, garden, s=42, color=rp.LAGOON[600], linewidth=1, edgecolor="white", zorder=4
)
offsets = [(0, -14), (8, -10), (-8, -9), (-10, 8), (3, 10), (10, -6), (10, 6), (-11, -3)]
for x, y, h, offset in zip(kitchen, garden, hours, offsets):
    ax.annotate(
        "Hour 1" if h == 1 else str(h),
        (x, y),
        xytext=offset,
        textcoords="offset points",
        ha="center",
        va="center",
        fontsize=9.5,
        fontweight="bold",
    )

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "36_connected_scatter.png")
