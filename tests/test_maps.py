"""Check that unreported results cannot masquerade as votes."""

import unittest

import numpy as np

from ryanplot import maps


class MapInputs(unittest.TestCase):
    def test_missing_data(self):
        for missing in (np.nan, np.inf, -np.inf):
            with self.assertRaisesRegex(ValueError, "finite"):
                maps.fade([3, missing, 4])
            with self.assertRaisesRegex(ValueError, "finite"):
                maps.margin_colors([0.1, missing, -0.1])

    def test_tie_and_density(self):
        np.testing.assert_allclose(maps.fade([5, 5]), [1, 1])
        self.assertTrue(np.isfinite(maps.margin_colors([-1, 0, 1])).all())
