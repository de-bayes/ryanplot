"""Measure the lag between two fitted trends at a given accuracy."""

from pathlib import Path

import numpy as np

import ryanplot as rp
from ryanplot import charts as C

rp.use()


def fit_band(t, y, xf):
    """Least-squares line through (t, y) and an approximate 95% interval for the mean, on xf."""
    n = t.size
    k, a = np.polyfit(t, y, 1)
    s = np.sqrt(np.sum((y - a - k * t) ** 2) / (n - 2))
    se = s * np.sqrt(1 / n + (xf - t.mean()) ** 2 / np.sum((t - t.mean()) ** 2))
    return k, a, a + k * xf, 2 * se


SLOPE, LAG = 28.0, 7 / 12  # Accuracy points per year and years of delay


def front(t):
    return 31 + SLOPE * (t - 2023.5)


def small(t):
    return front(t - LAG)


# (release date, points off the trend, label). Labels go on the far side of the dot from its own line.
F = [
    (2023.45, -2.5, "Finch 1"),
    (2023.75, 2.5, None),
    (2023.98, 1.5, None),
    (2024.33, 2.5, "Finch 2"),
    (2024.62, -2, None),
    (2024.75, 3, "Finch 3"),
    (2025.0, -2, None),
    (2025.2, 3, None),
    (2025.4, -2.5, None),
    (2025.55, -3, "Finch 4"),
    (2025.8, 2, None),
]
S = [
    (2023.82, -2.5, "Wren 1"),
    (2024.2, 2, None),
    (2024.4, -2.5, "Wren 2"),
    (2024.75, -2, None),
    (2024.86, -2.5, None),
    (2025.0, 2.5, "Wren 3"),
    (2025.2, -1.5, None),
    (2025.45, -2.5, "Wren 4"),
    (2025.65, 2, None),
    (2025.75, 1.5, None),
]
GROUPS = [
    ("Frontier models", F, front, rp.COBALT, rp.tint(rp.COBALT, 0.32)),
    ("Small models", S, small, rp.OBS["coral"], rp.tint(rp.OBS["coral"], 0.22)),
]

fig, ax = rp.frame(
    "Time to reach the same accuracy",
    "Science questions answered correctly by model release date",
    size=(6.4, 4.8),
    legend_rows=1,
    source="Illustrative data",
)
C.key(fig, [(name, c, "lm:o") for name, _, _, c, _ in GROUPS])
xf = np.linspace(2023.3, 2025.8, 200)
fits = []
for name, pts, line, c, band in GROUPS:
    t = np.array([p[0] for p in pts])
    y = line(t) + np.array([p[1] for p in pts])
    k, a, mid, hw = fit_band(t, y, xf)
    fits.append((k, a))
    ax.fill_between(xf, mid - hw, mid + hw, color=band, lw=0, zorder=1)
    ax.plot(xf, mid, color=c, lw=2, solid_capstyle="round", zorder=2)
    ax.plot(t, y, "o", ms=5.6, color=c, mec=rp.BRIGHT_EDGE, mew=0.5, zorder=4)
    for (ti, _, lab), yi in zip(pts, y):
        if lab:  # Keep the label on the outside of the line.
            left = yi > line(ti)
            ax.annotate(
                lab,
                (ti, yi),
                xytext=(-6 if left else 6, 0),
                textcoords="offset points",
                ha="right" if left else "left",
                va="center",
                fontsize=8.8,
                color=rp.INK,
                zorder=5,
            )

# The lag, measured where both fits sit at the same accuracy: a flat double-headed arrow between the two lines.
Y = 46
(kf, af), (ks, as_) = fits
x0, x1 = (Y - af) / kf, (Y - as_) / ks
lag_months = (x1 - x0) * 12
ax.annotate(
    "",
    xy=(x1, Y),
    xytext=(x0, Y),
    zorder=6,
    arrowprops={
        "arrowstyle": "<|-|>",
        "color": rp.INK,
        "lw": 1.1,
        "mutation_scale": 9,
        "shrinkA": 3,
        "shrinkB": 3,
    },
)
ax.text(
    x0 + 0.65 * (x1 - x0),
    Y + 1.2,
    f"{lag_months:.0f} months",
    ha="center",
    va="bottom",
    fontsize=9.5,
    color=rp.INK,
    fontweight="bold",
    zorder=6,
)

ax.set_ylim(0, 100)
ax.set_yticks([0, 20, 40, 60, 80, 100])
rp.pct(ax)
ax.set_xlim(2023.3, 2025.9)
ax.set_xticks(
    [2023.5, 2024, 2024.5, 2025, 2025.5],
    ["Jul 2023", "Jan 2024", "Jul 2024", "Jan 2025", "Jul 2025"],
)
ax.grid(False, axis="x")  # lines take horizontal hairlines only
ax.set_ylabel("Accuracy")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "24_lag_arrow.png")
