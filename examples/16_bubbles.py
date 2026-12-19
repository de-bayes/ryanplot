"""Use circle area to show population on two log axes."""

from pathlib import Path

import ryanplot as rp

rp.use()

# name, region, people per sq mi (urban area), share of commuters on transit (%), population (millions)
METROS = [
    ("City A", "Northeast", 5300, 31.0, 19.5),
    ("City B", "Northeast", 2300, 12.5, 4.9),
    ("City C", "Northeast", 2700, 9.0, 6.2),
    ("City D", "Northeast", 1900, 5.5, 2.4),
    ("City E", "Northeast", 2100, 2.5, 1.7),
    ("City F", "South", 3400, 11.5, 6.3),
    ("City G", "South", 1700, 2.8, 6.1),
    ("City H", "South", 2900, 2.2, 7.1),
    ("City I", "South", 2800, 1.3, 7.6),
    ("City J", "South", 4400, 3.3, 6.1),
    ("City K", "South", 1500, 1.2, 2.0),
    ("City L", "Midwest", 3100, 10.5, 9.4),
    ("City M", "Midwest", 2600, 4.2, 3.7),
    ("City N", "Midwest", 2600, 1.4, 4.3),
    ("City O", "Midwest", 2100, 1.8, 2.8),
    ("City P", "Midwest", 2500, 1.5, 2.1),
    ("City Q", "West", 7000, 4.8, 13.0),
    ("City R", "West", 6800, 14.5, 4.7),
    ("City S", "West", 3300, 8.0, 4.0),
    ("City T", "West", 3900, 3.8, 3.0),
    ("City U", "West", 3700, 1.6, 5.0),
    ("City V", "West", 3500, 5.0, 2.5),
    ("City W", "West", 4100, 2.6, 3.3),
]
REGIONS = ["Northeast", "South", "Midwest", "West"]
COLOR = dict(zip(REGIONS, rp.BRIGHT))

name, reg, dens, transit, pop = zip(*METROS)
fig, ax = rp.frame(
    "Density and transit use",
    "Circle area shows population. Color shows region",
    size=(6.4, 4.8),
    legend_rows=1,
    source="Illustrative data",
)
rp.legend(fig, [(r, COLOR[r], "dot") for r in REGIONS])

rp.bubbles(ax, dens, transit, pop, [COLOR[r] for r in reg], max_size=1700)
# Label the three largest cities just outside their bubbles.
for k, side in [("City A", "left"), ("City Q", "bottom"), ("City L", "top")]:
    i = name.index(k)
    rp.bubble_label(ax, dens[i], transit[i], pop[i], k, side, color=COLOR[reg[i]])
ax.set_xscale("log")
ax.set_yscale("log")
ax.minorticks_off()
ax.set_xlim(1000, 8000)
ax.set_ylim(0.5, 64)  # each axis ends on a tick, doublings evenly spaced
ax.set_xticks([1000, 2000, 4000, 8000], ["1,000", "2,000", "4,000", "8,000"])
ax.set_yticks(
    [0.5, 1, 2, 4, 8, 16, 32, 64], ["0.5%", "1%", "2%", "4%", "8%", "16%", "32%", "64%"]
)
ax.grid(True, axis="both")
ax.set_xlabel("People per square mile (log scale)")
ax.set_ylabel("On transit (log scale)")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "16_bubbles.png")
