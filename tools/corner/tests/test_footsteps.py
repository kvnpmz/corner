import sys
import unittest
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT), str(PROJECT.parent / "tools/corner")]
import footsteps


class Footsteps(unittest.TestCase):
    def test_landings_and_sound(self):
        walks = {"M": [0.25, -0.75, 0.0, -0.0, 0.4, 0.0], "X": [0.0, 0.0, -0.5, 0.5, 0.4, 0.2]}
        self.assertEqual(
            footsteps.contacts(walks, start=10),
            [(10.25, "M", "L"), (12.0, "M", "R"), (12.5, "X", "R"), (15.0, "M", "L")],
        )
        x = footsteps.shoe(np.random.default_rng(123), "M")
        y = footsteps.shoe(np.random.default_rng(123), "X", frequency=190)
        np.testing.assert_array_equal(x, y)
        self.assertEqual(x.ndim, 1)
        self.assertTrue(0.15 < len(x) / 48000 < 0.30)
        self.assertTrue(0 < np.max(abs(x)) <= 1)
        self.assertEqual(x[0], x[-1])
