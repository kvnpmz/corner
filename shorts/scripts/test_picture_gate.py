#!/usr/bin/env python3
"""Unit tests for picture_gate.  Run: python -m unittest test_picture_gate"""
import json
import os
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


def text_frame(im, label="HELLO"):
    """Same picture with a burned-in subtitle in the lower third."""
    h, w = im.shape[:2]
    y1 = int(0.725 * h)
    x = int(0.12 * w)
    out = im.copy()
    cv2.putText(out, label, (x, y1 - 4), cv2.FONT_HERSHEY_SIMPLEX, 1.6,
                (0, 0, 0), 9, cv2.LINE_AA)
    cv2.putText(out, label, (x, y1 - 4), cv2.FONT_HERSHEY_SIMPLEX, 1.6,
                (255, 255, 255), 4, cv2.LINE_AA)
    return out


TEXT_BAND = (0.08, 0.64, 0.86, 0.10)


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


class SamplingRule(unittest.TestCase):
    """t67: samples are the shot interior, never its transitions."""

    def test_c01_window_avoids_the_whip(self):
        w = pg.sample_times(0.0, 4.3)
        self.assertEqual(w["window"], [0.215, 4.085])
        self.assertEqual((w["start"], w["mid"], w["end"]),
                         (0.215, 2.15, 4.085))
        self.assertFalse(w["narrow"])
        # the t64 samples that motivated t67 fall outside the window
        self.assertLess(0.05, w["window"][0])
        self.assertGreater(4.25, w["window"][1])
        # and the end sample is clear of the measured 0.1 s whip (>= 4.2)
        self.assertLessEqual(w["end"], 4.15)

    def test_margin_is_five_percent_clamped(self):
        self.assertAlmostEqual(pg.sample_times(0.0, 10.0)["margin"], 0.30)
        self.assertAlmostEqual(pg.sample_times(0.0, 1.0)["margin"], 0.15)
        self.assertAlmostEqual(pg.sample_times(0.0, 4.3)["margin"], 0.215)

    def test_narrow_shot_keeps_three_distinct_samples(self):
        w = pg.sample_times(4.3, 4.4)          # shot_002, 0.1 s whip
        self.assertTrue(w["narrow"])
        self.assertLess(w["start"], w["mid"])
        self.assertLess(w["mid"], w["end"])
        self.assertGreaterEqual(w["start"], 4.3)
        self.assertLessEqual(w["end"], 4.4)

    def test_declared_transition_widens_the_trim(self):
        w = pg.sample_times(12.733, 21.967, [(12.5, 13.033)])
        self.assertAlmostEqual(w["start"], 13.083)   # span end + 0.05 settle
        w = pg.sample_times(0.0, 4.3, [(4.0, 4.3)])
        self.assertAlmostEqual(w["end"], 3.95)       # 0.30 span + 0.05

    def test_discover_samples_places_interior_times(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        proj = Path(tmp.name) / "proj"
        (proj / "scene").mkdir(parents=True)
        (proj / "preview" / "stills").mkdir(parents=True)
        (proj / "scene" / "spec.json").write_text(
            json.dumps({"scenes": [{"id": "c01", "t0": 0.0, "t1": 4.3}]}),
            encoding="utf-8")
        for name, t in (("00_c01_start.png", 0.05), ("00_c01.png", 2.15),
                        ("00_c01_end.png", 4.25)):
            p = write_tmp(proj / "preview" / "stills", name, scene())
            p.with_suffix(".json").write_text(json.dumps({"t": t}),
                                              encoding="utf-8")
        samples, missing = pg.discover_samples(proj, None, [])
        self.assertEqual(missing, [])
        got = {s["tag"]: s["ref_t"] for s in samples}
        self.assertEqual(got, {"start": 0.215, "mid": 2.15, "end": 4.085})
        self.assertEqual({s["rendered_t"] for s in samples},
                         {0.05, 2.15, 4.25})

    def test_stale_still_is_named_not_re_labelled(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        still = write_tmp(tmp.name, "end.png", scene())
        sample = {"shot": "c01", "tag": "end", "ref_t": 4.085,
                  "window": [0.215, 4.085], "rendered_t": 4.25,
                  "still": str(still)}
        with mock.patch.object(pg, "ref_frame", return_value=scene()):
            rep = pg.evaluate([sample], "ref.mp4")
        self.assertFalse(rep["ok"])
        self.assertTrue(any("c01/end still rendered at 4.250" in b
                            for b in rep["bad"]), rep["bad"])
        self.assertTrue(rep["samples"][0].get("error"))

    def test_out_of_window_sample_is_named(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        still = write_tmp(tmp.name, "end.png", scene())
        sample = {"shot": "c01", "tag": "mid", "ref_t": 4.25,
                  "window": [0.215, 4.085], "still": str(still)}
        with mock.patch.object(pg, "ref_frame", return_value=scene()):
            rep = pg.evaluate([sample], "ref.mp4")
        self.assertTrue(any("c01/mid t=4.250 outside shot interior"
                            in b for b in rep["bad"]), rep["bad"])

    def test_inside_window_has_no_placement_miss(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        still = write_tmp(tmp.name, "mid.png", scene())
        sample = {"shot": "c01", "tag": "mid", "ref_t": 4.08,
                  "window": [0.215, 4.085], "still": str(still)}
        with mock.patch.object(pg, "ref_frame", return_value=scene()):
            rep = pg.evaluate([sample], "ref.mp4")
        self.assertFalse(any("outside shot interior" in b for b in rep["bad"]))


class OverlayMasking(unittest.TestCase):
    """t67: subtitle/overlay rectangles are excluded from coverage/centroid."""

    def test_descriptor_excludes_the_text_band(self):
        base = scene()
        framed = text_frame(base)
        plain = pg.descriptor(framed)
        masked = pg.descriptor(framed, [TEXT_BAND])
        ref_masked = pg.descriptor(base, [TEXT_BAND])
        self.assertGreater(abs(plain[2] - pg.descriptor(base)[2]), 0.02)
        for a, b in zip(masked, ref_masked):
            self.assertAlmostEqual(a, b, places=6)

    def test_two_time_masks_both_images_to_the_picture(self):
        ref = trip()
        gen = [text_frame(x, label) for x, label in
               zip(ref, ("A", "BB", "CCC"))]
        self.assertLess(pg.two_time_consistency(gen, ref)["score"], 1.0)
        masked = pg.two_time_consistency(gen, ref,
                                         ref_boxes=[[TEXT_BAND]] * 3)
        self.assertEqual(masked["score"], 1.0)

    def test_timeline_boxes_at_time_and_picture_entries_skipped(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p = Path(tmp.name) / "timeline.json"
        p.write_text(json.dumps({"text": [
            {"kind": "subtitle", "t0": 2.5, "t1": 3.2,
             "bbox": [0.1, 0.65, 0.8, 0.06], "part_of_picture": False},
            {"kind": "subtitle", "t0": 0.0, "t1": 9.0,
             "bbox": [0.0, 0.0, 1.0, 1.0], "part_of_picture": True},
        ]}), encoding="utf-8")
        ov = pg.OverlayMask.from_paths(timeline=p)
        self.assertEqual(len(ov.events), 1)
        self.assertEqual(ov.boxes(2.9, scene()), [(0.1, 0.65, 0.8, 0.06)])
        self.assertEqual(ov.boxes(2.0, scene()), [])

    def test_srt_fallback_uses_a_detected_text_band(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        srt = Path(tmp.name) / "subs.srt"
        srt.write_text("1\n00:00:00,100 --> 00:00:02,000\nhello\n",
                       encoding="utf-8")
        cues = pg.parse_srt(srt)
        self.assertEqual(cues, [(0.1, 2.0)])
        ov = pg.OverlayMask.from_paths(subtitles=srt)
        band = ov.boxes(1.0, text_frame(scene()))
        self.assertEqual(len(band), 1)
        self.assertLess(band[0][1], 0.67)          # covers the text rows
        self.assertGreater(band[0][1] + band[0][3], 0.71)
        self.assertEqual(ov.boxes(3.0, text_frame(scene())), [])
        self.assertIsNone(pg.text_band(scene()))

    def test_mask_resolves_from_the_reference_analysis(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        refdir = Path(tmp.name) / "ref"
        pack = refdir / "analysis" / "packaging"
        pack.mkdir(parents=True)
        (pack / "timeline.json").write_text(json.dumps({"text": [
            {"kind": "subtitle", "t0": 0.0, "t1": 1.0,
             "bbox": [0.1, 0.66, 0.8, 0.06]}]}), encoding="utf-8")
        ov = pg.overlay_mask(ref_path=str(refdir / "video.mp4"))
        self.assertTrue(ov.active())
        self.assertEqual(len(ov.events), 1)


class AcceptanceMode(unittest.TestCase):
    """Option C: two_time gates, ssim/edge stay as non-gating diagnostics."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name

    def _run(self, gen_by_tag, ref_by_tag, acceptance=pg.ACCEPTANCE_STRICT):
        samples, refs = [], {}
        for i, tag in enumerate(("start", "mid", "end")):
            samples.append({
                "shot": "c01", "tag": tag, "ref_t": float(i),
                "still": str(write_tmp(self.dir, tag + ".png", gen_by_tag(tag))),
            })
            refs[float(i)] = ref_by_tag(tag)
        with mock.patch.object(pg, "ref_frame",
                               side_effect=lambda p, t: refs[float(t)]):
            return pg.evaluate(samples, "ref.mp4", acceptance=acceptance)

    @staticmethod
    def _ref(tag):
        return {"start": scene(grow=0.0), "mid": scene(grow=0.25),
                "end": scene(grow=0.5)}[tag]

    @staticmethod
    def _shifted(im, dy=25):
        return np.roll(im, dy, axis=0)

    def test_strict_rejects_offset_track(self):
        rep = self._run(lambda t: self._shifted(self._ref(t)), self._ref)
        self.assertFalse(rep["ok"])
        self.assertEqual(rep["acceptance"], pg.ACCEPTANCE_STRICT)
        self.assertTrue(any((" ssim " in b) or (" edge " in b)
                            for b in rep["bad"]), rep["bad"])
        self.assertEqual(rep["diagnostics"], [])

    def test_two_time_accepts_same_track_non_gating_metrics(self):
        rep = self._run(lambda t: self._shifted(self._ref(t)), self._ref,
                        acceptance=pg.ACCEPTANCE_TWO_TIME)
        self.assertTrue(rep["ok"], rep["gating"])
        self.assertEqual(rep["gating"], [])
        self.assertTrue(rep["diagnostics"])
        self.assertTrue(all((" ssim " in b) or (" edge " in b)
                            for b in rep["diagnostics"]), rep["diagnostics"])
        self.assertTrue(any("two_time" not in b for b in rep["bad"]))
        self.assertEqual(rep["acceptance"], pg.ACCEPTANCE_TWO_TIME)

    def test_two_time_still_fails_a_static_track(self):
        static = scene()
        rep = self._run(lambda t: static, self._ref,
                        acceptance=pg.ACCEPTANCE_TWO_TIME)
        self.assertFalse(rep["ok"])
        self.assertTrue(any("c01/two_time" in b for b in rep["gating"]),
                        rep["gating"])

    def test_two_time_still_fails_a_stale_still(self):
        still = write_tmp(self.dir, "end.png", scene())
        sample = {"shot": "c01", "tag": "end", "ref_t": 4.085,
                  "window": [0.215, 4.085], "rendered_t": 4.25,
                  "still": str(still)}
        with mock.patch.object(pg, "ref_frame", return_value=scene()):
            rep = pg.evaluate([sample], "ref.mp4",
                              acceptance=pg.ACCEPTANCE_TWO_TIME)
        self.assertFalse(rep["ok"])
        self.assertTrue(any("stale" in b for b in rep["gating"]), rep["gating"])

    def test_two_time_still_fails_a_missing_sample(self):
        samples = [{"shot": "c01", "tag": "mid", "ref_t": 1.0,
                    "still": str(write_tmp(self.dir, "mid.png", scene()))}]
        with mock.patch.object(pg, "ref_frame", return_value=scene()):
            rep = pg.evaluate(samples, "ref.mp4",
                              acceptance=pg.ACCEPTANCE_TWO_TIME)
        self.assertFalse(rep["ok"])
        self.assertTrue(any("incomplete" in b for b in rep["gating"]),
                        rep["gating"])

    def test_unknown_acceptance_is_rejected(self):
        with self.assertRaises(ValueError):
            pg.evaluate([], "ref.mp4", acceptance="lenient")

    def test_manifest_still_carries_its_sidecar_time(self):
        still = write_tmp(self.dir, "end.png", scene())
        Path(still).with_suffix(".json").write_text(
            json.dumps({"t": 4.085}), encoding="utf-8")
        manifest = Path(self.dir) / "samples.json"
        manifest.write_text(json.dumps([{
            "shot": "c01", "tag": "end", "ref_t": 4.25,
            "still": str(still)}]), encoding="utf-8")
        proj = Path(self.dir) / "proj"
        proj.mkdir()
        samples, missing = pg.discover_samples(proj, str(manifest))
        self.assertEqual(missing, [])
        self.assertEqual(samples[0]["rendered_t"], 4.085)
        with mock.patch.object(pg, "ref_frame", return_value=scene()):
            rep = pg.evaluate(samples, "ref.mp4",
                              acceptance=pg.ACCEPTANCE_TWO_TIME)
        self.assertFalse(rep["ok"])
        self.assertTrue(any("stale" in b for b in rep["gating"]), rep["gating"])


class GateStillsAcceptance(unittest.TestCase):
    """gate_stills --two-time-only wires the mode through and returns its rc."""

    def setUp(self):
        import gate_stills
        self.gs = gate_stills

    def _report(self, ok):
        return {"ok": ok, "acceptance": "two_time", "samples": [],
                "two_time": [], "bad": [], "diagnostics": [],
                "gating": [], "thresholds": {"ssim": 0.812, "edge": 0.429,
                                             "two_time": 5.0 / 6.0}}

    def test_two_time_mode_passes_and_is_forwarded(self):
        with mock.patch.object(pg, "gate_project",
                               return_value=self._report(True)) as gp, \
                mock.patch.object(pg, "print_result"), \
                mock.patch.object(self.gs, "acceptance_mode",
                                  return_value="two_time"):
            rc = self.gs.strict_picture_gate(Path("."))
        self.assertEqual(rc, 0)
        self.assertEqual(gp.call_args.kwargs.get("acceptance"), "two_time")

    def test_two_time_mode_fails_and_is_forwarded(self):
        report = self._report(False)
        report["gating"] = ["c01/two_time 0.500 < 0.833"]
        with mock.patch.object(pg, "gate_project",
                               return_value=report) as gp, \
                mock.patch.object(pg, "print_result"), \
                mock.patch.object(self.gs, "acceptance_mode",
                                  return_value="two_time"):
            rc = self.gs.strict_picture_gate(Path("."))
        self.assertEqual(rc, 1)
        self.assertEqual(gp.call_args.kwargs.get("acceptance"), "two_time")

    def test_default_mode_stays_strict(self):
        with mock.patch.object(pg, "gate_project",
                               return_value=self._report(True)), \
                mock.patch.object(pg, "print_result"), \
                mock.patch("sys.argv", ["gate_stills.py"]), \
                mock.patch.dict("os.environ", {}, clear=False):
            os.environ.pop("PICTURE_ACCEPTANCE", None)
            os.environ.pop("PICTURE_STRICT", None)
            rc = self.gs.strict_picture_gate(Path("."))
            self.assertEqual(self.gs.acceptance_mode(), "strict")
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
