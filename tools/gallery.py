"""Render the examples and build a browsable GitHub gallery."""

import argparse
import ast
import os
import subprocess
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GALLERY = ROOT / "gallery"
PLOTS = [
    ("ideology", "Ideology from donations"),
    ("09_eye_ranks", "Rank distributions"),
    ("34_drift_to_middle", "Regression to the mean"),
    ("18_labelled_line", "Direct labels"),
    ("35_gap_opens", "Cumulative totals"),
    ("22_pileup_multiples", "Aligned histograms"),
    ("31_two_panel_tradeoff", "Two measures side by side"),
    ("16_bubbles", "Bubble chart"),
    ("47_income_mountains", "Income mountains"),
    ("04_ranked_bars", "Ranked bars"),
    ("28_ladder_lines", "Ordered lines"),
    ("06_winrate", "Wins and ties"),
    ("15_architecture", "Model architecture"),
    ("01_line_steps", "Learning curves"),
    ("02_effort_sweep", "Effort sweep"),
    ("03_paired_bars", "Paired bars"),
    ("05_with_without", "Nested bars"),
    ("07_interval_clusters", "Grouped intervals"),
    ("08_frontier", "Pareto frontier"),
    ("10_series_bands", "Small multiples with bands"),
    ("11_binned_lines", "Binned lines"),
    ("12_table", "Benchmark table"),
    ("13_state_loop", "State diagram"),
    ("14_pipeline", "Branching pipeline"),
    ("17_rate_trend", "Growth projection"),
    ("19_line_family", "Family of curves"),
    ("23_price_fan", "Price trends"),
    ("24_lag_arrow", "Time lag"),
    ("25_doubling", "Doubling time"),
    ("29_loglog_bands", "Log scales with bands"),
    ("30_paired_intervals", "Paired bars with intervals"),
]


# Examples kept in the repository but left out of the article and gallery.
MORE = [
    ("41_moon_calendar", "Moon phases as a calendar"),
    ("42_nearest_choice", "Nearest choice"),
    ("43_chirp_ribbons", "Chirp ribbons"),
    ("44_rain_gauges", "Contours from gauges"),
    ("45_distance_contours", "Distance contours"),
    ("46_tide_actogram", "Actogram"),
]

def render(stem):
    """Run each example in a fresh process so plot settings stay local."""
    script = ROOT / "examples" / f"{stem}.py"
    env = {**os.environ, "MPLBACKEND": "Agg", "PYTHONPATH": str(ROOT), "RYANPLOT_SVG_DIR": str(GALLERY)}
    subprocess.run([sys.executable, script], check=True, cwd=ROOT, env=env)
    # Matplotlib adds a space at the end of each line of SVG path data.
    for path in GALLERY.glob(f"{stem}*.svg"):
        lines = path.read_text(encoding="utf-8").splitlines()
        path.write_text("".join(line.rstrip() + "\n" for line in lines), encoding="utf-8")


def cell(stem, title):
    """Use the example's opening sentence as alt text."""
    source = f"../examples/{stem}.py"
    script = ROOT / "examples" / f"{stem}.py"
    alt = ast.get_docstring(ast.parse(script.read_text(encoding="utf-8"))) or title
    thumb = "ideology_medium" if stem == "ideology" else stem
    return (
        '<td width="50%" valign="top">\n'
        f'<img src="{thumb}.svg" alt="{escape(alt)}"><br>\n'
        f'<a href="{source}"><strong>{escape(title)}</strong></a>'
        f' · <a href="{stem}.svg">Image</a>\n'
        "</td>"
    )


def write_index():
    """Write the GitHub gallery using the existing previews."""
    rows = [
        "# Plot gallery",
        "",
        (
            "Each title links to its Python script. The first chart compares fecGPT estimates "
            "from campaign donations with Voteview scores from floor votes. "
            f"Income mountains uses Gapminder data. The other {len(PLOTS) - 2} plots use illustrative data."
        ),
        "",
        "<table>",
    ]
    for i in range(0, len(PLOTS), 2):
        rows.append("<tr>")
        for stem, title in PLOTS[i : i + 2]:
            rows.append(cell(stem, title))
        rows.append("</tr>")
    rows += ["</table>", "", "[Back to ryanplot](../README.md)", ""]
    (GALLERY / "README.md").write_text("\n".join(rows), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-m", action="store_true", help="Update only the Markdown index.")
    args = parser.parse_args()
    GALLERY.mkdir(exist_ok=True)
    if not args.m:
        for stem, _ in PLOTS:
            print(f"{stem}.py", flush=True)
            render(stem)
    write_index()


if __name__ == "__main__":
    main()
