"""Show a three-way vote and two head-to-head votes where every home picks the closest stop."""

from pathlib import Path

import numpy as np
import ryanplot as rp

rp.use()
homes = np.arange(1, 26)
stops = {"West": 9.5, "Middle": 13.5, "East": 17.5}
colors = {"West": rp.FOG[500], "Middle": rp.OBS["coral"], "East": rp.FOG[500]}


def contest(choices):
    """Each candidate stop gets the closest homes on its stretch of road."""
    travel = np.array([np.abs(homes - stops[s]) for s in choices])
    assert np.all(np.diff(np.sort(travel, axis=0), axis=0)[0] > 0)
    return np.argmin(travel, axis=0)


fig, ax = rp.frame(
    "A vote on a bus stop",
    "Each of 25 homes votes for the closest site on the ballot.",
    size=(6.4, 4.3),
    left=0.035,
    right=0.965,
    bottom=0.104,
    source="Illustrative street, homes one block apart",
)
for y, choices in zip([2, 1, 0], [list(stops), ["West", "Middle"], ["Middle", "East"]]):
    align = {"West": "right", "Middle": "center", "East": "left"}
    picks = contest(choices)
    for k, name in enumerate(choices):
        voters = homes[picks == k]
        site = stops[name]
        color = colors[name]
        # The lines converge at the candidate stop.
        for x in voters:
            ax.plot([x, site], [y + 0.12, y + 0.59], lw=0.9, color=color, alpha=0.72)
        ax.plot(
            voters,
            [y + 0.12] * len(voters),
            marker="s",
            ms=7.8,
            mfc=color,
            mec="white",
            mew=0.6,
            linestyle="none",
        )
        ax.plot(site, y + 0.59, marker="o", ms=7, mfc=color, mec="white", mew=0.7)
        ax.text(
            site,
            y + 0.81,
            f"{name}  {len(voters)}",
            ha=align[name],
            va="center",
            color=rp.EMBER_RAMP[700] if name == "Middle" else rp.INK,
            weight="bold" if name == "Middle" else "normal",
            fontsize=10,
        )
ax.set(xlim=(0.58, 25.42), ylim=(0, 2.92))
ax.set_axis_off()
rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "42_nearest_choice.png")
