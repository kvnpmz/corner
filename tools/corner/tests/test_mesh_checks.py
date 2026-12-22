import sys
import unittest
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT), str(PROJECT.parent / "tools/corner")]
from types import SimpleNamespace

import mesh_checks as check
from ensemble import marv, perform, women
from model import Mesh
from pink_coupe import clearance


class MeshChecks(unittest.TestCase):
    def test_contacts_and_visible_costumes(self):
        face = np.array([[[0.0, 0, 0], [1, 0, 0], [0, 1, 0]]])
        spike = np.array([[[0.2, 0.2, -1], [0.2, 0.2, 1], [0.5, 0.6, 1]]])
        self.assertEqual(check.hits(face, spike), 2)
        self.assertEqual(len(clearance.crossings(spike, face)), 2)
        check.separate(face, spike + 2, 0, "miss")
        check.separate(face, face, 0, "touch")
        spike[:, :, 0] = 0
        check.separate(face, spike, 0, "edge")
        with self.assertRaisesRegex(AssertionError, "edge"):
            check.separate(face, spike, 0, "edge", include_edges=True)
        self.assertEqual(len(check.raised([face, spike], 0.7)), 1)

        cast = {k: mod.cast(k, {"eye": "eye" + k, "bind": {}}) for k, mod in [("M", marv), ("F", women)]}

        def person(k, f):
            p = perform.pose(perform.row(y=0.94, seat=0, lx=0.2, ly=0.85, rx=-0.2, ry=0.85), f)
            m = Mesh()
            cast[k].build(m, p)
            (marv if k == "M" else women).dress(m, cast[k], p)
            if f == 2:
                m.batches["cloth"][0][:, 0] += 0.01
                m.batches["elm"][0][:, 1] -= 0.02
                m.batches["flat"].append(np.repeat(m.batches["flat"][0][:1], 6, axis=0))
            return p, m

        play = SimpleNamespace(N=3, cut=[{"visible": s} for s in ("MF", "F", "M")], person=person, cast=cast)
        self.assertEqual(check.audit(play, [0, 1])["F"]["frames"], 2)

        def pairs(frame, people):
            yield "M", "spike", face, spike

        with self.assertRaisesRegex(AssertionError, "spike"):
            check.audit(play, [0], pairs=pairs, include_edges=True)
        result = check.audit(play, strict=False)["M"]
        self.assertEqual(result["frames"], 2)
        self.assertEqual(result["worst"]["zero"], (2, 2))
        self.assertEqual(result["worst"]["duplicates"], (1, 2))
        self.assertGreater(result["worst"]["join"][0], 0.009)
        self.assertLess(result["worst"]["sole"][0], -0.019)
        with self.assertRaises(AssertionError):
            check.audit(play)
