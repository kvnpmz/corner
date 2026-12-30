import sys
import unittest
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT), str(PROJECT.parent / "tools/corner")]
import look
import pink_coupe as coupe


class Glass(unittest.TestCase):
    def test_final_pass_readback(self):
        scope = look.Look(90, episode=coupe.shader(), samplers=coupe.SAMPLERS)
        coupe.upload(scope)
        lens = ([0, 1.35, 3.4], [0, 0.8, 0], 40)
        rgb = coupe.through_glass(scope, lens)
        buf = scope.ctx.buffer(reserve=scope.w * scope.h * 4)
        self.addCleanup(buf.release)
        self.assertIsNone(coupe.through_glass(scope, lens, readback=buf))
        rgba = np.frombuffer(buf.read(), np.uint8).reshape(scope.h, scope.w, 4)
        np.testing.assert_array_equal(rgb, rgba[::-1, :, :3])
        self.assertGreater(np.ptp(rgb), 10)
