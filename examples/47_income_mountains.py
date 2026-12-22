"""Stack income distributions by world region, with area as people."""

import csv
from pathlib import Path

import numpy as np

import ryanplot as rp

HERE = Path(__file__).resolve().parent
YEAR = 2025  # the data also has 1800 and 1975
# Gapminder's region colors, bottom of the stack to the top. The last number is where the name goes, in log2 dollars.
REGIONS = [
    ("europe", "Europe", "#ffe700", 5.7),
    ("americas", "Americas", "#7feb00", 5.2),
    ("africa", "Africa", "#00d5e9", 2.6),
    ("asia", "Asia", "#ff5872", 4.0),
]

with open(HERE / "data" / "world_incomes.csv", newline="", encoding="utf-8") as f:
    rows = [r for r in csv.DictReader(f) if int(r["year"]) == YEAR]

rp.use()
fig, ax = rp.frame(
    "How the world's incomes are spread",
    f"People by daily income in {YEAR}, inflation-adjusted dollars (log scale)",
    size=(6.4, 4.7),
    left=0.035,
    right=0.965,
    source="Gapminder (income, Gini, population), CC BY 4.0",
)
rp.watermark(ax, str(YEAR), 70)
ax.texts[0].set_position((0.83, 0.87))

base = 0
for key, name, color, at in REGIONS:
    x, people = np.array([(float(r["log2_income"]), float(r["people_per_doubling"]) / 1e9) for r in rows if r["region"] == key]).T
    ax.fill_between(x, base, base + people, fc=color, ec=rp.BRIGHT_EDGE, lw=0.8, zorder=3, joinstyle="round")
    i = np.abs(x - at).argmin()
    ax.text(at, (base + people / 2)[i], name, ha="center", va="center", fontsize=11, fontweight="bold", zorder=6)
    base = base + people

ax.set(xlim=(-3, 9), ylim=(0, base.max() * 1.04))
ax.set_xticks([-1, 1, 3, 5, 7], ["$0.50", "$2", "$8", "$32", "$128"])
ax.set_yticks([])
ax.grid(False)
ax.spines["bottom"].set_color(rp.INK)

rp.save(fig, HERE.parent / "out" / "47_income_mountains.png")
