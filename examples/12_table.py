"""Highlight the top two results in each row of a comparison table."""

from pathlib import Path

import ryanplot as rp

rp.use()
columns = ["Finch", "Wren", "Robin", "Starling", "Pipit"]
scores = [
    ("Arithmetic", "Mental calculations", [0.86, 0.83, 0.81, 0.85, 0.74]),
    ("Algebra", "Solve for x", [0.76, 0.74, 0.78, 0.71, 0.68]),
    ("Geometry", "Lengths and areas", [0.74, 0.75, 0.70, 0.65, 0.81]),
    ("Probability", "Conditional probabilities", [0.87, 0.80, 0.65, 0.77, 0.69]),
    ("Statistics", "Sampling and estimation", [0.77, 0.73, 0.62, 0.81, 0.55]),
]
rows = [
    {"name": topic, "sub": task, "values": [100 * p for p in values], "better": "high"}
    for topic, task, values in scores
]
fig, ax = rp.tables.table(
    rows,
    columns,
    title="Math scores",
    subtitle="Percentage correct on 100 questions per topic",
    footnotes=["Illustrative data"],
)

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "12_table.png")
