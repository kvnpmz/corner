import sys
import unittest
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT), str(PROJECT.parent / "tools/corner")]
from ensemble import hands, perform


class Hands(unittest.TestCase):
    def test_reachable_target_and_handle(self):
        p = perform.pose(perform.row(y=0.94, seat=0), 0)
        for sign, side in hands.SIDES:
            target = np.array([sign * 0.23, 1.17, 0.34])
            arm = hands.touching(
                side, target, [sign * 0.5, -1, -0.5], [0, 0, 1], [0, -1, 0], "pinch", "pinch"
            )
            hands.repose(p, {side: arm})
            np.testing.assert_allclose(hands.grip(p, side), target, atol=1e-8)
            thumb, faces = hands.hand_data(side)
            self.assertTrue(0 < np.sum(thumb > 0.45) < len(thumb))
            self.assertLess(faces.max(), len(thumb))
        q = np.array([[0.8, -0.6], [0.8, 0.6], [1.2, 0.0]])
        hands.wrap(q, np.array([[0, 1, 2]]), 1.0)
        self.assertGreaterEqual(q[:, 0].min(), 1.0 - 1e-9)
