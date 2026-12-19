"""Exercise public plotting calls with the noninteractive Matplotlib backend."""

import tempfile
import unittest
from pathlib import Path

import matplotlib as mpl
import numpy as np

mpl.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

import ryanplot as rp


class Figures(unittest.TestCase):
    def setUp(self):
        self.addCleanup(plt.close, "all")
        rp.use()

    def test_export(self):
        fig, ax = rp.frame("A line", "Distances in metres", source="Illustrative data")
        ax.plot([1, 2, 3], [2, 4, 3])
        self.assertEqual(fig.texts[-1].get_text(), "Illustrative data")
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "nested" / "line.png"
            rp.save(fig, output)
            self.assertFalse(plt.fignum_exists(fig.number))
            with Image.open(output) as image:
                self.assertEqual(image.width, 3840)
                self.assertNotEqual(image.convert("L").getextrema(), (255, 255))

    def test_overlap_warning(self):
        fig, ax = rp.frame("An example")
        ax.scatter([0.2], [0.3])
        ax.text(0.2, 0.3, "Label")
        self.assertIn("'Label' sits on a marker", rp.check_overlaps(fig))

    def test_categorical_markers(self):
        fig, ax = rp.frame("Categorical axis")
        ax.plot(["A", "B"], [2, 3], "o")
        self.assertEqual(rp.check_overlaps(fig), [])

    def test_shared_axes_preserve_negative_data(self):
        _, (a, b) = rp.frame("Residuals", ncols=2, sharey=True)
        a.plot([1, 2], [-0.2, 0.3])
        b.plot([1, 2], [-1.2, 0.3])
        a.set_yticks([-1, 0, 1])
        a.set_ylim(-1.3, 1.2)
        rp.snap(a)
        np.testing.assert_allclose(a.get_ylim(), [-2, 1])
        np.testing.assert_allclose(a.get_ylim(), b.get_ylim())

    def test_uneven_ticks_keep_their_limits(self):
        _, ax = rp.frame("Uneven steps")
        ax.set_yticks([1, 2, 4])
        ax.set_ylim(0, 5)
        rp.snap(ax)
        self.assertEqual(ax.get_ylim(), (0, 5))

    def test_interval_only_draws_supplied_bounds(self):
        _, ax = rp.frame("Intervals")
        rp.interval(ax, 1, 0.3, 0.1, 0.7)
        self.assertEqual(len(ax.lines), 2)
        np.testing.assert_allclose(ax.lines[0].get_ydata(), [0.1, 0.7])
        rp.interval(ax, 2, 0.5, 0.2, 0.8, 0.35, 0.6, horizontal=True)
        np.testing.assert_allclose(ax.lines[-2].get_xdata(), [0.35, 0.6])
        with self.assertRaises(ValueError):
            rp.interval(ax, 3, 0.4, 0.1, 0.9, lo50=0.3)

    def test_diagram_source_below_canvas(self):
        fig, ax = rp.diagram.canvas(600, 300, source="Illustrative data")
        rp.diagram.box(ax, 120, 50, 160, 50, label="Input")
        fig.canvas.draw()
        source = fig.texts[-1].get_window_extent()
        self.assertLess(source.y1, ax.transData.transform((0, 300))[1])
        self.assertGreaterEqual(source.y0, 0)

    def test_shift_directions_without_geopandas(self):
        _, ax = rp.frame("Shifts")
        points = ([0, 1], [0, 0])
        rp.maps.shift_arrows(ax, None, [0.02, -0.03], per_point=1, angle=0, points=points)
        rep, dem = ax.collections
        np.testing.assert_allclose(rep.get_segments()[0], [[1, 0], [4, 0]])
        np.testing.assert_allclose(dem.get_segments()[0], [[0, 0], [-2, 0]])
        np.testing.assert_allclose(rp.maps.fade([1, 1]), [1, 1])

    def test_seeded_threads(self):
        def render():
            return rp.silk.silk([0.25, 0.75], [0.6, 0.4], w=48, h=32, seed=1)

        img = render()
        self.assertEqual(img.shape, (32, 48, 3))
        self.assertLess(img.min(), 1)
        np.testing.assert_array_equal(img, render())

    def test_incomplete_grid(self):
        panels = [{"name": name, "series": {"Run": ([1, 2], [0.2, 0.7])}} for name in "ABC"]
        fig, axes = rp.charts.small_multiples(panels, "Three panels", ncols=2)
        self.assertFalse(axes[1, 1].get_visible())
        with tempfile.TemporaryDirectory() as tmp:
            rp.save(fig, Path(tmp) / "grid.png", dpi=80)

    def test_share_limits(self):
        for draw in (rp.charts.ranked_bars, rp.charts.graded_bars):
            _, ax = draw(["A", "B"], [0.8, 1.0], "Shares")
            rp.snap(ax)
            self.assertEqual(ax.get_ylim(), (0, 100))

    def test_more_than_five_densities(self):
        components = [(str(n), [1, 1, 2]) for n in range(6)]
        _, axes = rp.charts.density_stack([1, 2, 3], components, "Densities", size=(6.4, 10))
        self.assertEqual(len(axes[-1].collections), len(components))
        np.testing.assert_allclose(axes[-1].lines[0].get_ydata(), [0.4, 0.4, 0.8])

    def test_ties_receive_the_same_highlight(self):
        rows = [{"name": "Time", "values": [2, 2, 3], "better": "low"}]
        _, ax = rp.tables.table(rows, ["A", "B", "C"], title="Times")
        fills = [p.get_facecolor() for p in ax.patches if isinstance(p, mpl.patches.Rectangle)]
        self.assertEqual(len(fills), 3)
        self.assertEqual(fills[0], fills[1])
        self.assertNotEqual(fills[0], fills[2])

    def test_effort_sweep_flat_at_share_bounds(self):
        for level in (0, 1):
            with self.subTest(level=level):
                panel = {"name": "Trial", "x": [1, 2], "y": [level, level]}
                _, (ax,) = rp.charts.effort_sweep([panel], "Sweep")
                rp.snap(ax)
                low, high = ax.get_ylim()
                self.assertTrue(0 <= low < high <= 1)
                self.assertTrue(low <= level <= high)

    def test_effort_sweep_fine_percentage_ticks(self):
        panel = {"name": "Trial", "x": [1, 2], "y": [0.009, 0.010]}
        _, (ax,) = rp.charts.effort_sweep([panel], "Sweep")
        rp.snap(ax)
        values = [float(t.get_text().removesuffix("%")) for t in ax.get_yticklabels()]
        np.testing.assert_allclose(values, ax.get_yticks() * 100)

    def test_ranked_bars_ink_above_short_bars(self):
        for base in (None, [0.02, 0, 0.6]):
            with self.subTest(base=base):
                fig, ax = rp.charts.ranked_bars(
                    ["A", "B", "C"], [0, 0.03, 0.89], "Testing", color=rp.COBALT, base=base
                )
                self.assertEqual(rp.check_overlaps(fig), [])
                for text in ax.texts:
                    if text.get_text() in {"0.0", "2.0", "3.0"}:
                        self.assertEqual(text.get_color(), rp.ink())
                        self.assertEqual(text.get_va(), "bottom")
                        self.assertGreater(text.get_position()[1], float(text.get_text()))
                    if text.get_text() == "89.0":
                        self.assertEqual(text.get_va(), "top")

    def test_small_multiples_percent_stays_bounded(self):
        panel = {"name": "Trial", "series": {"Run": ([1, 2, 3], [0, 0.91, 1])}}
        _, axes = rp.charts.small_multiples([panel], "Shares", percent=True)
        ax = axes[0, 0]
        rp.snap(ax)
        self.assertEqual(ax.get_ylim(), (0, 1))
        self.assertTrue(all(0 <= v <= 1 for v in ax.get_yticks()))
        self.assertFalse(ax.lines[0].get_clip_on())
