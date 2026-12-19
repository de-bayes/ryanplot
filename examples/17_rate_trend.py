"""Distinguish observations from projections on a log axis."""

from pathlib import Path

import numpy as np

import ryanplot as rp

rp.use()
rng = np.random.default_rng(7)
cyc = np.array([2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024])
top = np.array(
    [2.1, 3.0, 4.6, 6.5, 10.8, 15.5, 22.0, 34.0]
)  # Leading campaign receipts in millions
ctx_x = np.repeat(cyc, 14) + rng.uniform(-0.6, 0.6, cyc.size * 14)
ctx_y = np.repeat(top, 14) * np.clip(
    np.exp(rng.normal(-1.9, 0.75, cyc.size * 14)), 0.06, 0.95
)

b, a = np.polyfit(cyc, np.log(top), 1)
rate = np.exp(2 * b)
xf = np.linspace(2010, 2028, 217)
fit = np.exp(a + b * xf)
# A 90% prediction band uses the t critical value for six residual degrees of freedom.
residuals = np.log(top) - (a + b * cyc)
spread = np.sqrt(np.sum(residuals**2) / (len(cyc) - 2)) * np.sqrt(
    1 + 1 / len(cyc) + (xf - cyc.mean()) ** 2 / np.sum((cyc - cyc.mean()) ** 2)
)
SPLIT = 2025
BLUE = rp.COBALT
CTX = "#C7CACA"

fig, ax = rp.frame(
    "Small donations by cycle",
    "Total from donations under $200 to each campaign (log scale)",
    size=(6.4, 4.6),
    source="Illustrative data",
)
ax.axvspan(SPLIT, 2028.6, color="#F6F6F6", lw=0, zorder=0)
ax.axvline(SPLIT, color=rp.NEUTRAL[2], lw=0.8, ls=(0, (3, 3)), zorder=1)
for x, t in ((2017.5, "OBSERVED"), (2026.8, "PROJECTED")):
    ax.text(
        x,
        480,
        " ".join(t),
        ha="center",
        fontsize=7.6,
        color=rp.MUTED,
        fontweight="bold",
    )
ax.scatter(ctx_x, ctx_y, s=18, color=CTX, edgecolors="white", lw=0.5, zorder=2)
ax.fill_between(
    xf,
    fit * np.exp(-spread * 1.943),
    fit * np.exp(spread * 1.943),
    color=rp.MINT,
    lw=0,
    zorder=2,
)
ax.plot(
    xf[xf <= SPLIT],
    fit[xf <= SPLIT],
    color=BLUE,
    lw=1.8,
    solid_capstyle="round",
    zorder=3,
)
ax.plot(
    xf[xf >= SPLIT],
    fit[xf >= SPLIT],
    color=BLUE,
    lw=1.8,
    ls=(0, (2.6, 1.8)),
    dash_capstyle="butt",
    zorder=3,
)
ax.plot(cyc, top, "o", ms=5.5, color=BLUE, mec=rp.BRIGHT_EDGE, mew=0.5, zorder=4)
p26 = np.exp(a + b * 2026)
ax.plot(
    2026, p26, "o", ms=6, mfc="white", mec=BLUE, mew=1.4, zorder=4
)  # the projected cycle, hollow

# Match label colors to the two groups.
ax.text(
    2013.0,
    12.5,
    "Leading\ncampaign",
    ha="center",
    fontsize=9.5,
    color=rp.INK,
    linespacing=1.1,
)
ax.text(
    2015.2,
    0.115,
    "Other campaigns",
    ha="center",
    fontsize=9.5,
    color="#A9AEAE",
    fontweight="bold",
)
# The rate, pointed at the projected line with a curved arrow.
xa = 2026.9
ya = np.exp(a + b * xa)
ax.annotate(
    f"{rate:.1f}x/cycle",
    xy=(xa, ya * 0.83),
    xytext=(xa + 0.35, ya * 0.36),
    fontsize=9,
    color=rp.INK,
    fontweight="bold",
    ha="center",
    va="top",
    arrowprops={
        "arrowstyle": "-|>",
        "color": rp.INK,
        "lw": 0.9,
        "mutation_scale": 8,
        "connectionstyle": "arc3,rad=-0.35",
        "shrinkA": 2,
        "shrinkB": 0,
    },
)
ax.set_yscale("log")
ax.minorticks_off()
ax.set_ylim(0.1, 1000)
ax.set_xlim(2009, 2028.6)
ax.set_yticks([0.1, 1, 10, 100, 1000], ["$0.1M", "$1M", "$10M", "$100M", "$1B"])
ax.set_xticks([2010, 2014, 2018, 2022, 2026])
fig.axes[0].set_ylabel("Receipts")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "17_rate_trend.png")
