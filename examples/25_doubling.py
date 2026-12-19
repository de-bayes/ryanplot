"""Show an exponential trend on a log time axis."""

from pathlib import Path

import numpy as np

import ryanplot as rp

rp.use()


DOUBLE = 7  # months


def trend(t):
    return (
        np.log2(60) + (t - 2025.2) * 12 / DOUBLE
    )  # log2 minutes: one hour in early 2025


# (release date, doublings off the trend, label)
PTS = [
    (2019.2, 0.0, "Finch 1"),
    (2020.42, 0.7, "Finch 2"),
    (2022.2, -0.8, None),
    (2023.2, 0.8, "Finch 3"),
    (2023.85, -0.6, None),
    (2024.4, 0.4, None),
    (2024.55, -0.8, None),
    (2024.8, 0.8, None),
    (2025.15, 0.6, None),
    (2025.3, -0.4, None),
    (2025.6, -0.5, "Finch 4"),
]
t = np.array([p[0] for p in PTS])
y = trend(t) + np.array([p[1] for p in PTS])
lo, hi = y - 1.2, y + 1.5  # 95% interval for each model, in doublings

k, a = np.polyfit(t, y, 1)
months = 12 / k  # the doubling time the callout prints
n = t.size
s = np.sqrt(np.sum((y - a - k * t) ** 2) / (n - 2))
xf = np.sort(np.r_[np.linspace(2019.2, 2027, 300), t.max()])
mid = a + k * xf
# 95% confidence band with nine residual degrees of freedom.
hw = 2.262 * s * np.sqrt(1 / n + (xf - t.mean()) ** 2 / np.sum((t - t.mean()) ** 2))


def m(v):
    return 2.0**v  # Convert doublings back to minutes.


fig, ax = rp.frame(
    "Model performance on longer tasks",
    "Human time for tasks a model completes half the time (log scale)",
    size=(6.4, 4.8),
    source="Illustrative data",
)
ax.fill_between(
    xf, m(mid - hw), m(mid + hw), color=rp.tint(rp.COBALT, 0.2), lw=0, zorder=1
)
inside = xf <= t.max()
ax.plot(
    xf[inside], m(mid[inside]), color=rp.COBALT, lw=2, solid_capstyle="round", zorder=2
)
ax.plot(
    xf[xf >= t.max()],
    m(mid[xf >= t.max()]),
    color=rp.COBALT,
    lw=2,
    ls=(0, (2.6, 1.8)),
    dash_capstyle="butt",
    zorder=2,
)
# Draw the verticals in data units and the caps in points.
ax.vlines(t, m(lo), m(hi), color=rp.NEUTRAL[2], lw=1.1, zorder=3)
for v in (lo, hi):
    ax.plot(t, m(v), "_", ms=4.5, mew=1.1, color=rp.NEUTRAL[2], ls="", zorder=3)
ax.plot(t, m(y), "o", ms=7, color=rp.COBALT, mec=rp.INK, mew=0.7, zorder=4)
for (ti, _, lab), yi in zip(PTS, y):
    if lab:  # Keep the label on the outside of the line.
        left = yi > trend(ti)
        ax.annotate(
            lab,
            (ti, m(yi)),
            xytext=(-8 if left else 8, 0),
            textcoords="offset points",
            ha="right" if left else "left",
            va="center",
            fontsize=9,
            color=rp.INK,
            zorder=5,
        )
ax.text(
    2026.85,
    m(np.log2(1 / 60) + 1.2),
    f"Doubles every {months:.0f} months",
    ha="right",
    va="bottom",
    fontsize=10,
    color=rp.INK,
    fontweight="bold",
)

ax.set_yscale("log")
ax.minorticks_off()
ax.set_ylim(1 / 60, 24 * 60)
ax.set_yticks(
    [1 / 60, 1, 10, 60, 8 * 60, 24 * 60],
    ["1 sec", "1 min", "10 min", "1 hr", "8 hrs", "1 day"],
)
ax.set_xlim(2018.6, 2027)
ax.set_xticks([2019, 2021, 2023, 2025, 2027])
ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}")
ax.grid(False, axis="x")  # lines take horizontal hairlines only
ax.set_ylabel("Task length for a human")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "25_doubling.png")
