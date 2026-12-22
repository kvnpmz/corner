import sys
import unittest
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT), str(PROJECT.parent / "tools/corner")]
import marv_pistol as pistol
import pistol_aim as aim


class Aim(unittest.TestCase):
    def test_flash_and_clearance(self):
        shoulder = np.array([0.3, 1.5, 0.1])
        for target, options in [
            ([-3.0, 0.0, 1.0], {}),
            ([1.0, 5.0, -0.2], {"plate": 0.78, "rise": 4, "push": 0.24, "level": False}),
        ]:
            at, d = aim.ray(pistol.PEAK, shoulder, target, **options)
            self.assertLess(aim.ray_gap(at, d, target), 1e-8)
            self.assertAlmostEqual(np.linalg.norm(d), 1.0)
            tip, turn = aim.place(pistol.PEAK, shoulder, target, **options)
            np.testing.assert_allclose(tip + turn @ pistol.muzzle(pistol.PEAK)[:3, 3], at)
        face = np.array([[2.0, -1, -1], [2.0, 1, -1], [2.0, 0, 1]])
        args = [np.zeros(3), np.array([3.0, 0.0, 0.0])]
        aim.check_insert(
            *args, {"behind": face - [3, 0, 0], "lens": [2, 2, 0]}, margin=0.5, frames=range(26, 34)
        )
        with self.assertRaisesRegex(AssertionError, "set"):
            aim.check_insert(*args, {"set": face})
        with self.assertRaises(ValueError):
            aim.place(31, shoulder, shoulder)
