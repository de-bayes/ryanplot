"""Draw every night's moon for a year as a calendar of discs, lit share computed from the orbit."""

import datetime as dt
from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Polygon

import ryanplot as rp

HERE = Path(__file__).resolve().parent
YEAR = 2027


def lit_share(when):
    """Illuminated fraction and waxing flag from Meeus, Astronomical Algorithms, chapters 47 and 48."""
    jd = when.timestamp() / 86400 + 2440587.5
    t = (jd - 2451545.0) / 36525
    d = np.radians((297.8501921 + 445267.1114034 * t) % 360)  # elongation of the Moon from the Sun
    m = np.radians((357.5291092 + 35999.0502909 * t) % 360)  # Sun's mean anomaly
    mp = np.radians((134.9633964 + 477198.8675055 * t) % 360)  # Moon's mean anomaly
    phase = 180 - np.degrees(d) - 6.289 * np.sin(mp) + 2.1 * np.sin(m) - 1.274 * np.sin(2 * d - mp) \
        - 0.658 * np.sin(2 * d) - 0.214 * np.sin(2 * mp) - 0.11 * np.sin(d)
    return (1 + np.cos(np.radians(phase))) / 2, np.sin(d) > 0


def lit_shape(x, y, r, k, waxing):
    """The lit part as seen from the north: a half disc joined to half of the terminator ellipse."""
    phi = np.linspace(-np.pi / 2, np.pi / 2, 60)
    side = 1 if waxing else -1
    rim = np.column_stack([side * r * np.cos(phi), r * np.sin(phi)])
    edge = np.column_stack([side * r * (1 - 2 * k) * np.cos(phi[::-1]), r * np.sin(phi[::-1])])
    return np.vstack([rim, edge]) + [x, y]


rp.use()
fig, ax = rp.frame(
    f"Every moon of {YEAR}",
    "Share of the Moon lit at 9 p.m. in Chicago, one disc per night",
    size=(6.4, 4.1),
    left=0.07,
    right=0.985,
    source="Computed from the Moon's orbit with the phase formulas in Meeus, Astronomical Algorithms, chapters 47 and 48",
)
r = 0.4
for month in range(1, 13):
    first = dt.date(YEAR, month, 1)
    for day in range(1, 32):
        try:
            night = first.replace(day=day)
        except ValueError:
            break
        # 9 p.m. Central Standard Time is 3 a.m. UTC the next day.
        when = dt.datetime(night.year, night.month, night.day, 21, tzinfo=dt.timezone(dt.timedelta(hours=-6)))
        k, waxing = lit_share(when)
        ax.add_patch(Circle((day, month), r, fc=rp.FOG[100], lw=0))
        ax.add_patch(Polygon(lit_shape(day, month, r, k, waxing), fc=rp.GOLD[400], lw=0))
    ax.text(0.2, month, first.strftime("%b"), ha="right", va="center", fontsize=8, color=rp.muted())

for day in (1, 10, 20, 31):
    ax.text(day, 0.05, str(day), ha="center", va="bottom", fontsize=7.5, color=rp.muted())
ax.set(xlim=(-0.6, 31.6), ylim=(12.6, -0.3), aspect="equal")
ax.set_axis_off()

rp.save(fig, HERE.parent / "out" / "41_moon_calendar.png")
