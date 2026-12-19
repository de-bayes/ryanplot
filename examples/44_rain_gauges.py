"""Contour one storm's rainfall two ways: from airport gauges alone and from volunteer gauges."""

import csv
from pathlib import Path

import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Polygon

import ryanplot as rp

HERE = Path(__file__).resolve().parent
# Iowa Environmental Mesonet: CoCoRaHS reports for the 24 hours to 7 a.m. July 3, 2023
# and airport (ASOS) totals for the calendar day of July 2, in inches.
gauges = list(csv.DictReader(open(HERE / "data" / "chicago_rain_2023_07_02.csv")))
shore = np.array([[float(r["lon"]), float(r["lat"])] for r in csv.DictReader(open(HERE / "data" / "illinois_outline.csv"))])

west, east, south, north = -88.3, -87.38, 41.6, 42.15
# Squash longitude so distances come out roughly true at this latitude.
squash = np.cos(np.radians((south + north) / 2))


def surface(points, values, lon, lat, power=2):
    """Inverse distance weighting: each cell takes a weighted average of every gauge."""
    dx = (lon[..., None] - points[:, 0]) * squash
    dy = lat[..., None] - points[:, 1]
    w = 1 / np.maximum(np.hypot(dx, dy), 1e-6) ** power
    return (w * values).sum(-1) / w.sum(-1)


lon, lat = np.meshgrid(np.linspace(west, east, 320), np.linspace(south, north, 240))
levels = [0, 1, 2, 3, 4, 5, 7]
cmap = ListedColormap([rp.FOG[50]] + [rp.PLUM_RAMP[s] for s in (100, 200, 300, 500, 700)])
norm = BoundaryNorm(levels, cmap.N)

rp.use()
fig, axes = rp.frame(
    "One storm, two maps",
    "Rain over Chicago on July 2, 2023, drawn from each set of gauges",
    size=(6.4, 4.3),
    ncols=2,
    left=0.035,
    right=0.965,
    wspace=0.06,
    legend_rows=2,  # the second row leaves room for the panel titles
    source="Iowa Environmental Mesonet: airport ASOS and CoCoRaHS volunteer gauges. Inverse distance weighting",
)
rp.legend(fig, [("Under 1 in", rp.FOG[100], "box")] + [(f"{a} to {b}", cmap(i + 1), "box") for i, (a, b) in enumerate(zip(levels[1:], levels[2:]))])

for ax, network in zip(axes, ["airport", "volunteer"]):
    pts = [g for g in gauges if g["network"] == network]
    xy = np.array([[float(g["lon"]), float(g["lat"])] for g in pts])
    inches = np.array([float(g["inches"]) for g in pts])
    label = f"{len(pts)} {network} gauges"
    rain = surface(xy, inches, lon, lat)
    land = Polygon(shore, transform=ax.transData)
    filled = ax.contourf(lon, lat, rain, levels=levels, cmap=cmap, norm=norm, extend="max")
    filled.set_clip_path(land)
    ax.add_patch(Polygon(shore, fc="none", ec=rp.FOG[400], lw=0.6))
    ax.scatter(*xy.T, s=7 if network == "volunteer" else 16, c=rp.INK, ec="white", lw=0.5, zorder=3)
    wettest = inches.argmax()
    ax.annotate(f"{inches[wettest]:.2f} in", xy[wettest], xytext=(10, -2), textcoords="offset points", ha="left", va="center", fontsize=8, color=rp.INK)
    ax.text(-87.47, 41.74, "Lake\nMichigan", fontsize=7.5, color=rp.muted(), ha="center", style="italic")
    ax.set_title(label, fontsize=10.4, loc="left", pad=10)
    ax.set(xlim=(west, east), ylim=(south, north), aspect=1 / squash)
    ax.set_axis_off()

rp.save(fig, HERE.parent / "out" / "44_rain_gauges.png")
