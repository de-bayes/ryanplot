"""Draw the rising tone of five merging pairs as ribbons, width showing the strain at Earth."""

from pathlib import Path

import numpy as np

import ryanplot as rp

HERE = Path(__file__).resolve().parent
# GWOSC event portal (GWTC-1 and GWTC-2.1 confident events): source-frame chirp mass and total mass
# in solar masses, redshift, luminosity distance in megaparsecs.
events = {
    "GW170817": (1.186, 2.73, 0.01, 40, "two neutron stars"),
    "GW190425": (1.44, 3.4, 0.03, 150, "neutron stars"),
    "GW190814": (6.11, 25.9, 0.05, 230, "black hole, light partner"),
    "GW151226": (8.9, 21.7, 0.1, 460, "black holes"),
    "GW150914": (27.9, 64.6, 0.1, 470, "first detection"),
}
SUN = 4.925491e-6  # G times one solar mass over c cubed, in seconds


def track(chirp, total, z):
    """Leading-order chirp: frequency against time before merger, cut at the innermost stable orbit."""
    mc = chirp * (1 + z) * SUN  # the detector sees masses stretched by the redshift
    f_end = 1 / (6**1.5 * np.pi * total * (1 + z) * SUN)
    tau = np.geomspace(1e3, 1e-4, 900)
    f = (5 / (256 * tau)) ** 0.375 * mc**-0.625 / np.pi
    keep = (f >= 20) & (f <= f_end)
    return tau[keep], f[keep], mc


rp.use()
fig, ax = rp.frame(
    "Lighter pairs sing longer",
    "Frequency of the gravitational wave before five mergers. Ribbon width shows strain at Earth",
    size=(6.4, 4.6),
    left=0.11,
    right=0.76,
    source="GWOSC event catalog. Leading-order chirp from each chirp mass, stopped at the last stable orbit",
)
colors = [rp.OBS["gold"], rp.OBS["coral"], rp.OBS["pink"], rp.OBS["purple"], rp.LAGOON[500]]
tracks = {name: track(*v[:3]) for name, v in events.items()}
# Strain amplitude scales as chirp mass to the 5/3 times frequency to the 2/3 over distance.
strain = {n: mc ** (5 / 3) * f ** (2 / 3) / events[n][3] for n, (_, f, mc) in tracks.items()}
top = max(s.max() for s in strain.values())
for (name, (tau, f, _)), color in zip(tracks.items(), colors):
    half = 0.004 + 0.16 * strain[name] / top  # half-width in decades of frequency
    ax.fill_between(tau, f * 10**-half, f * 10**half, color=color, alpha=0.32, lw=0)
    ax.plot(tau, f, color=color, lw=1.3)
    dx, dy, ha = {"GW170817": (5, 9, "left"), "GW190425": (5, -10, "left"), "GW190814": (4, 24, "left"),
                  "GW151226": (5, -14, "left")}.get(name, (5, 0, "left"))
    ax.annotate(f"{name}\n{events[name][4]}", (tau[-1], f[-1]), xytext=(dx, dy), textcoords="offset points",
                va="center", ha=ha, fontsize=7.4, linespacing=1.1, color=rp.ink())

ax.set_xscale("log")
ax.set_yscale("log")
ax.minorticks_off()
ax.set_xlim(1e3, 1e-3)
ax.set_ylim(20, 2000)
ax.set_xticks([1e3, 1e2, 10, 1, 0.1, 0.01, 1e-3], ["1,000 s", "100", "10", "1", "0.1", "0.01", "0.001"])
ax.set_yticks([20, 50, 100, 200, 500, 1000, 2000], ["20 Hz", "50", "100", "200", "500", "1,000", "2,000"])
ax.set_xlabel("Time before merger, log scale")
ax.set_ylabel("Frequency, log scale")

rp.save(fig, HERE.parent / "out" / "43_chirp_ribbons.png")
