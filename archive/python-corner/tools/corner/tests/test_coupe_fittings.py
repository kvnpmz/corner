import sys
import unittest
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT), str(PROJECT.parent / "tools/corner")]
from ensemble import marv
from model import Mesh, ry
from pink_coupe import Controls, fittings
from pink_coupe.cabin import HUB


class Fittings(unittest.TestCase):
    def test_seated_and_parked(self):
        ctrl = Controls(front_steer=10)
        pos, R = np.array([2.0, 0.3, -0.5]), ry(57)
        straight = fittings.ride(0, driver=True)
        p = fittings.ride(0, driver=True, controls=ctrl, pos=pos, rot=R)
        local = fittings.ride(0, driver=True, controls=ctrl)
        for bone, point in local["P"].items():
            np.testing.assert_allclose(p["P"][bone], pos + R @ point, atol=1e-8)
        for side in "LR":
            finger = fittings.norm(np.array([0.0, 0.29, 1.0])) * 0.084
            radial = straight["P"]["wrist." + side] + finger - HUB
            expected = HUB + ctrl.rotation("steering") @ radial - finger
            np.testing.assert_allclose(p["P"]["wrist." + side], pos + R @ expected, atol=1e-7)
        passenger = fittings.ride(0, driver=False)
        self.assertLess(passenger["P"]["root"][0], 0)
        with self.assertRaisesRegex(ValueError, "reach"):
            fittings.ride(0, driver=True, controls=Controls(front_steer=25))
        man = marv.cast("M", {"eye": "eyeM", "bind": {}})
        m = Mesh()
        man.draw(m, p)
        fittings.belt(m, p, 1, pos=pos, rot=R)
        np.testing.assert_allclose(p["strap"][-1], pos + R @ [0.805, 1.067, -0.52])
        self.assertTrue(np.isfinite(p["strap"]).all())
        counts = []
        for ticket in (False, True):
            m = Mesh()
            fittings.wipers(m, ticket)
            counts.append(len(m.pack()["flat"]))
        self.assertEqual(counts[1] - counts[0], 42)
