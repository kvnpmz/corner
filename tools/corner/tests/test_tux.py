import sys
import unittest
from contextlib import chdir
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT), str(PROJECT.parent / "tools/corner")]
from unittest.mock import patch

from ensemble import men, perform, tux
from model import Mesh, ry


class Tux(unittest.TestCase):
    def test_cast_and_earpiece(self):
        self.enterContext(chdir(PROJECT))
        self.enterContext(patch.object(sys, "path", sys.path.copy()))
        with patch.dict(men.LIBRARY, clear=True), patch.dict(men.PLAIN, clear=True):
            man = tux.cast("M", tux.paint("M"))
            p = tux.pose(perform.row(y=0.94, seat=0, yaw=45), 0)
            m = Mesh()
            tux.build(m, man, p)
            tux.dress(m, man, p)
            self.assertIn("Mfront", m.pack())
            self.assertIsNone(man.design["crown"])
            self.assertTrue(m.pack().keys() <= men.LIBRARY.keys() | men.PLAIN.keys())
            ear = Mesh()
            tux.earpiece(ear, p)
            local = (ear.pack()["metal"][:, :3] - p["H"]) @ ry(45)
            self.assertLess(np.linalg.norm(local - tux.EAR, axis=1).min(), 0.012)
            self.assertLess(local[:, 1].min(), -0.14)
