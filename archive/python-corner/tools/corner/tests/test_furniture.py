import sys
import unittest
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT), str(PROJECT.parent / "tools/corner")]
from ensemble import gus, perform
from ensemble.furniture import Surface, clipped_y, hooks
from mesh_checks import examine
from model import Mesh


class Furniture(unittest.TestCase):
    def test_lip_and_seat(self):
        table = Surface(0.4, 0.6, 1, 0.8, 0.76)
        seat = Surface(0.4, 0, 0.5, 0.5, 0.46)
        p = hooks({}, table, seat)
        q = np.array([[0.4, 0.59, 0], [0.3, 0.60, 0.3], [0.5, 0.70, 0.3]])
        faces = np.array([[0, 1, 2]])
        p["press_coat"](q, faces)
        self.assertGreaterEqual(clipped_y(q[faces], 0.1985).min(), table.height)
        self.assertEqual(q[0, 1], 0.59)
        points = np.array([[0.4, 0.4, 0.22], [0.4, 0.4, 1.5], [2, 0.4, 0.22], [0.4, 0.1, 0.05]])
        for op in (p["press"], lambda q: p["touch"]("R", q), p["cushion"]):
            v = points.copy()
            op(v)
            self.assertGreaterEqual(v[0, 1], seat.height if op is p["cushion"] else table.height)
            np.testing.assert_array_equal(v[1:], points[1:])
        self.assertNotEqual(p["seat_key"], hooks({}, table, Surface(0.4, 0, 0.5, 0.3, 0.46))["seat_key"])
        man = gus.cast("G", {"eye": "eyeG", "bind": {}})
        row = perform.row(x=0.4, y=0.554, lx=0.6, ly=0.76, lz=0.3, rx=0.2, ry=0.76, rz=0.3)
        for frame in (0, 1):
            pose = hooks(perform.pose(row, frame), table, seat)
            mesh = Mesh()
            man.draw(mesh, pose)
            result = examine(pose, mesh, man.design["maps"])
            self.assertAlmostEqual(result["sole"], 0.0, places=6)
            self.assertEqual(result["join"], 0.0)
