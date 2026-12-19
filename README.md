<h1 align="center"><img src=".github/header.webp" alt="ryanplot" width="100%"></h1>

A little Matplotlib library and a growing collection of plots. [Browse the gallery](gallery/README.md) and follow a title to its Python script.

## Make a plot

From this folder, in a virtual environment with Python 3.11 or newer, run

```sh
python -m pip install .
python examples/ideology.py
```

Open `out/ideology.png`. The [script](examples/ideology.py) draws all 770 lines from my fecGPT chart. Each one connects an estimate based on donations to a [Voteview score](https://voteview.com/articles/data_help_members) based on floor votes. I’ve highlighted five of them. The same script writes narrower versions to `out/ideology_medium.png` and `out/ideology_mobile.png`.

To make your own version, replace the pairs in `scores` with the values for the top and bottom scales and edit `highlights` to label a few lines. The plotted scores are rounded to four decimal places. The script includes the numbers it needs, so you can run it offline.

## Try another one

The other scripts in [examples](examples/) use illustrative data. Each writes a PNG to `out/`. Pick one close to the plot you want, replace the data and change the source line.

* [Cumulative totals](examples/35_gap_opens.py) shows eight hours of water use. I used the same readings for an extra [connected scatterplot](examples/36_connected_scatter.py). Follow the arrows to see how the two readings changed together.
* [Two measures side by side](examples/31_two_panel_tradeoff.py) takes its cue from the plots in [On-Policy Distillation](https://thinkingmachines.ai/blog/on-policy-distillation/) at Thinking Machines Lab.
* [Aligned histograms](examples/22_pileup_multiples.py) adapts Elana Levin Schtulberg’s [chart of marathon finish times](https://www.datawrapper.de/blog/marathon-times) at Datawrapper.

## Start from scratch

```python
import ryanplot as rp

rp.use()
fig, ax = rp.frame("A week of bike trips", "Rides per day", source="Illustrative data")
ax.plot(["Mon", "Tue", "Wed", "Thu", "Fri"], [124, 165, 138, 183, 216],
        color=rp.COBALT, marker="o", linewidth=2)
ax.set_yticks([0, 50, 100, 150, 200, 250])
rp.save(fig, "out/rides.png")
```

`rp.use()` sets Matplotlib defaults. `rp.frame()` leaves room for the title and source. You can use regular Matplotlib methods on the axes. `rp.save()` writes a 3,840-pixel-wide image and closes the figure. Pass `dpi=150` for a smaller draft.

## Rebuild the gallery

```sh
python tools/gallery.py
python -m unittest discover -s tests
```

The gallery script renders the examples and updates the SVGs and the [gallery](gallery/README.md). To add a plot, start from a script in [examples](examples/), give it a unique filename and add its filename stem and title to `PLOTS` in [tools/gallery.py](tools/gallery.py).

## More examples

These scripts live in [examples](examples/) without a spot in the gallery yet. The ones that draw real data have it bundled in [examples/data](examples/data/), so they run offline.

* [Moon calendar](examples/41_moon_calendar.py) draws every night of 2027 as a disc, lit share computed from the Moon's orbit.
* [Nearest choice](examples/42_nearest_choice.py) shows a three-way vote where every home picks the closest bus stop. Illustrative data.
* [Chirp ribbons](examples/43_chirp_ribbons.py) traces the rising tone of five gravitational-wave events from their catalog masses.
* [Contours from gauges](examples/44_rain_gauges.py) maps the July 2, 2023 Chicago storm twice, from airport gauges and from volunteer gauges.
* [Distance contours](examples/45_distance_contours.py) finds the best drone base for four clinics by average and by longest flight. Illustrative data.
* [Actogram](examples/46_tide_actogram.py) stacks four weeks of Boston Harbor water levels, one row per day.

Run `python -m unittest tests.test_examples` to render them.

## License

MIT. See [LICENSE](LICENSE). You can publish charts made with ryanplot without a credit line. Please credit the source of your data. The data in `examples/data/` keeps its own terms.
