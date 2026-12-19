"""Run the repository-only examples and check each one renders cleanly from its bundled data."""

import os
import subprocess
import sys
import unittest
from pathlib import Path

from PIL import Image

from tools.gallery import MORE

ROOT = Path(__file__).resolve().parents[1]


class MoreExamples(unittest.TestCase):
    def test_render(self):
        env = {**os.environ, "MPLBACKEND": "Agg", "PYTHONPATH": str(ROOT)}
        for stem, _ in MORE:
            with self.subTest(stem):
                out = ROOT / "out" / f"{stem}.png"
                out.unlink(missing_ok=True)
                run = subprocess.run([sys.executable, ROOT / "examples" / f"{stem}.py"], cwd=ROOT, env=env,
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertNotIn("ryanplot overlap", run.stderr)
                with Image.open(out) as image:
                    self.assertEqual(image.width, 3840)


if __name__ == "__main__":
    unittest.main()
