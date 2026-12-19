import unittest
from pathlib import Path

from tools.gallery import MORE, PLOTS

ROOT = Path(__file__).resolve().parents[1]
STEMS = [stem for stem, _ in PLOTS]
EXAMPLES = set(STEMS) | {"36_connected_scatter"}


class Gallery(unittest.TestCase):
    def test_gallery(self):
        self.assertEqual(STEMS[0], "ideology")
        self.assertEqual(len(STEMS), len(set(STEMS)))
        self.assertEqual({p.stem for p in (ROOT / "examples").glob("*.py")}, EXAMPLES | {stem for stem, _ in MORE})
        gallery = (ROOT / "gallery/README.md").read_text(encoding="utf-8")
        for stem in STEMS:
            self.assertIn(f"../examples/{stem}.py", gallery)
            self.assertIn(f'href="{stem}.svg"', gallery)


if __name__ == "__main__":
    unittest.main()
