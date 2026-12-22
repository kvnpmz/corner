import sys
import unittest
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT), str(PROJECT.parent / "tools/corner")]
import look
import street_life as street
from model import Mesh


class Street(unittest.TestCase):
    def test_plant_paint_and_occlusion(self):
        scope = look.Look(90)
        street.upload(scope)
        for kind in ["car", "van", "truck", "tram"]:
            m = Mesh()
            street.place(m, street.vehicle(kind, 2), [2, 0, 3])
            self.assertTrue(m.pack().keys() <= scope.atlas.keys())
            self.assertTrue(all(np.isfinite(v).all() for v in m.pack().values()))
        soles = []
        for f in (2, 3):
            m = Mesh()
            street.walker(m, 0, f, [0, 0, 0], 35, sideways=lambda t: 0.003 * t)
            shoes = m.pack()["elm"]
            soles.append(shoes[abs(shoes[:, 1]) < 1e-6, :3])
        self.assertGreater(len(soles[0]), 0)
        np.testing.assert_allclose(*soles, atol=1e-6)
        m = Mesh()
        for i, x in enumerate([-0.42, 0.42]):
            street.walker(m, i, 0, [x, 0, 0], still=True)
        lens = (np.array([0.0, 1.0, 4.0]), np.array([0.0, 1.0, 0.0]), 44)
        scene = [m.pack()]
        image = scope.render([{"mesh": scene[0]}], lens)
        self.assertGreater(np.ptp(image), 10)
        self.assertEqual(street.crowd(scope.ctx, lens, scene), 2)
        wall = Mesh()
        wall.box([0, 1, 2], [4, 4, 0.1], "666666", "plaster")
        self.assertEqual(street.crowd(scope.ctx, lens, scene + [wall.pack()]), 0)
