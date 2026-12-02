#!/usr/bin/env python3
"""Unit tests for picture_gate.  Run: python -m unittest test_picture_gate"""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import cv2
import numpy as np

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import picture_gate as pg


def scene(shift=0.0, grow=0.0):
    """Synthetic bunker-ish BGR frame: tan floor, grey wall, blue box."""
    h, w = 640, 360
    im = np.zeros((h, w, 3), np.uint8)
    im[:, :] = (106, 167, 200)                 # BGR tan
    im[:h // 3, :] = (138, 128, 119)           # grey wall band
    x0 = int(w * 0.15)
    x1 = x0 + int(w * (0.2 + 0.55 * grow))
    im[int(h * 0.40):int(h * 0.85), x0:x1] = (216, 87, 36)  # blue box
    cv2.circle(im, (int(w * (0.50 + 0.2 * shift)), int(h * 0.3)),
               30, (255, 216, 128), -1)        # cyan light
    return im


def trip(gens=("start", "mid", "end"), g=(0.0, 0.25, 0.5)):
    return [scene(grow=x) for x in g]


def write_tmp(tmp, name, im):
    p = Path(tmp) / name
    cv2.imwrite(str(p), im)
    return p


class Metrics(unittest.TestCase):
    def test_ssim_identity(self):
        a = scene()
        self.assertAlmostEqual(pg.ssim(a, a), 1.0, places=5)

    def test_ssim_negative(self):
        a = scene()
        rng = np.random.default_rng(7)
        noise = rng.integers(0, 255, a.shape, dtype=np.uint8)
        self.assertLess(pg.ssim(a, noise), pg.T_SSIM)          # negative
        self.assertGreater(pg.ssim(a, scene(shift=0.2)), pg.T_SSIM)

    def test_edge_identity_and_negative(self):
        a = scene()
        self.assertAlmostEqual(pg.edge_agreement(a, a), 1.0, places=5)
        blank = np.full_like(a, 120)
        self.assertLess(pg.edge_agreement(a, blank), 0.01)     # negative
        rotated = cv2.rotate(a, cv2.ROTATE_180)
        self.assertLess(pg.edge_agreement(a, rotated), pg.T_EDGE)  # negative
        self.assertGreater(pg.edge_agreement(a, scene(shift=1.0)), pg.T_EDGE)

    def test_two_time_same_direction_passes(self):
        ref = trip()
        self.assertEqual(pg.two_time_consistency(ref, ref)["score"], 1.0)

    def test_two_time_reversed_fails(self):
        ref = trip()
        self.assertLess(pg.two_time_consistency(list(reversed(ref)), ref)["score"],
                        pg.T_TWO_TIME)                         # negative

    def test_two_time_static_fails(self):
        ref = trip()
        static = [scene() for _ in range(3)]
        self.assertLess(pg.two_time_consistency(static, ref)["score"],
                        pg.T_TWO_TIME)                         # negative

    def test_thresholds_documented_formula(self):
        th = pg.thresholds()
        self.assertEqual(th["ssim"], round((0.8442911848287875 + 0.7794050363140577) / 2, 3))
        self.assertEqual(th["edge"], round((0.5125337771763953 + 0.34486546146117314) / 2, 3))
        self.assertAlmostEqual(th["two_time"], 5.0 / 6.0, places=6)


class GateNaming(unittest.TestCase):
    """A miss must be named, per metric, and the gate must fail."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name

    def _run(self, gen_by_tag, ref_by_tag):
        samples, refs = [], {}
        for i, tag in enumerate(("start", "mid", "end")):
            samples.append({
                "shot": "c01", "tag": tag, "ref_t": float(i),
                "still": str(write_tmp(self.dir, tag + ".png", gen_by_tag(tag))),
            })
            refs[float(i)] = ref_by_tag(tag)
        with mock.patch.object(pg, "ref_frame",
                               side_effect=lambda p, t: refs[float(t)]):
            return pg.evaluate(samples, "ref.mp4")

    def test_ssim_miss_named(self):
        noise = np.random.default_rng(3).integers(
            0, 255, (640, 360, 3), dtype=np.uint8)
        rep = self._run(lambda t: noise, lambda t: scene())
        self.assertFalse(rep["ok"])
        self.assertTrue(any("c01/start ssim" in b for b in rep["bad"]), rep["bad"])

    def test_edge_miss_named(self):
        blank = np.full((640, 360, 3), 120, np.uint8)
        rep = self._run(lambda t: blank, lambda t: scene())
        self.assertFalse(rep["ok"])
        self.assertTrue(any("c01/start edge" in b for b in rep["bad"]), rep["bad"])

    def test_two_time_miss_named(self):
        ref = {"start": scene(grow=0.0), "mid": scene(grow=0.25),
               "end": scene(grow=0.5)}
        static = {t: scene() for t in ref}
        rep = self._run(lambda t: static[t], lambda t: ref[t])
        self.assertFalse(rep["ok"])
        self.assertTrue(any("c01/two_time" in b for b in rep["bad"]), rep["bad"])

    def test_missing_sample_named(self):
        samples = [{"shot": "c01", "tag": "mid", "ref_t": 1.0,
                    "still": str(write_tmp(self.dir, "mid.png", scene()))}]
        with mock.patch.object(pg, "ref_frame", return_value=scene()):
            rep = pg.evaluate(samples, "ref.mp4")
        self.assertTrue(any("c01/two_time incomplete" in b for b in rep["bad"]))


if __name__ == "__main__":
    unittest.main()
