#!/usr/bin/env python3
"""Unit tests for t84_shot_fix (no Blender, no reference frames)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import t83_shot_solve as t83  # noqa: E402
import t84_shot_fix as t84  # noqa: E402

TOL = t84.TOL


class SafeTargets(unittest.TestCase):
    def test_ref_beyond_tolerance_is_scaled(self):
        tg = {"shots": {"c01": {"d01": [0.05, -0.06, 0.004],
                                "d12": [-0.02, 0.001, 0.09]}}}
        out = t84.safe_targets(tg, margin=1.3)["shots"]["c01"]
        self.assertEqual(out["d01"], [0.065, -0.078, 0.0])
        self.assertEqual(out["d12"], [-0.026, 0.0, 0.117])

    def test_threshold_is_the_gate_tolerance(self):
        tg = {"shots": {"c01": {"d01": [0.0, 0.0, 0.0],
                                "d12": [0.0, 0.0, 0.0]}}}
        out = t84.safe_targets(tg)["shots"]["c01"]
        self.assertEqual(out["d01"], [0.0, 0.0, 0.0])
        tol = t84.safe_targets({"shots": {"x": {"d01": [0.2, 0.2, 0.2],
                                                "d12": [0.0, 0.0, 0.0]}}})
        out2 = tol["shots"]["x"]["d01"]
        self.assertAlmostEqual(out2[0], 0.2 * 1.3)

    def test_raw_is_kept(self):
        tg = {"shots": {"c01": {"d01": [0.05, 0.0, 0.0],
                                "d12": [0.0, 0.0, 0.0]}}}
        out = t84.safe_targets(tg)["shots"]["c01"]
        self.assertEqual(out["raw"]["d01"][0], 0.05)
        self.assertEqual(out["d01"][0], 0.065)


class Checks(unittest.TestCase):
    def test_inside_band_passes_on_both_sides(self):
        self.assertTrue(t84.check_ok(0.004, 0.003, 0))
        self.assertTrue(t84.check_ok(-0.009, 0.008, 0))

    def test_one_side_outside_fails(self):
        self.assertFalse(t84.check_ok(0.02, 0.0, 0))
        self.assertFalse(t84.check_ok(0.03, 0.0, 1))
        self.assertTrue(t84.check_ok(0.03, 0.05, 1))

    def test_same_sign_beyond_tolerance_passes(self):
        self.assertTrue(t84.check_ok(0.05, 0.08, 0))
        self.assertFalse(t84.check_ok(-0.05, 0.08, 0))

    def test_hits_counts_six_rows(self):
        raw = {"d01": [0.05, 0.0, 0.0], "d12": [0.0, 0.03, 0.0]}
        self.assertEqual(t84.hits_of([0.05, 0.0, 0.0], [0.0, 0.03, 0.0], raw),
                         6)
        self.assertEqual(t84.hits_of([0.05, 0.09, 0.0], [0.0, 0.03, 0.0], raw),
                         5)


class WeightedSolve(unittest.TestCase):
    def test_step_moves_one_anchor_to_target(self):
        """A synthetic Jacobian: yaw moves cx, rad moves coverage."""
        k = len(t83.KNOBS)
        eps = t83.EPS
        jac = {}
        for tag in ("start", "mid", "end"):
            j = np.zeros((3, k))
            j[0, 2] = 1.0      # coverage <- rad
            j[1, 0] = 0.1      # cx <- yaw (per degree)
            j[2, 1] = 0.1      # cy <- pitch
            jac[tag] = j
        d0 = {"start": np.array([0.10, 0.30, 0.30]),
              "mid": np.array([0.12, 0.32, 0.30]),
              "end": np.array([0.13, 0.33, 0.30])}
        refd = {"d01": [0.04, 0.0, 0.0], "d12": [0.0, 0.0, 0.0]}
        cur = {k2: [0.0, 0.0, 0.0] for k2 in t83.CAMS}, {}
        cam, _actors = t84.solve_weighted(d0, jac, refd, cur, lam=0.02,
                                          max_step=3.0)
        # d01 needs coverage +0.04 at mid: rad +0.02 (eps 0.08 * 0.25 units).
        self.assertGreater(cam["rad"][1], 0.0)
        self.assertLess(abs(cam["yaw"][0]), 1.0)   # ridge only
        self.assertGreater(cam["rad"][1], 0.005)
        self.assertLess(abs(cam["rad"][0]), 0.02)
        self.assertLess(abs(cam["rad"][2]), 0.02)


if __name__ == "__main__":
    unittest.main()
