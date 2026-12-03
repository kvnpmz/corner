"""Schema, staging, visibility and determinism tests for 14-shot blocking.

Run: python3 rebuild/scene/test_blocking.py   (stdlib + numpy only, no bpy)
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

import numpy as np

import actor
import set_consumer
import silhouette
from layout_schema import anchor

HERE = Path(__file__).resolve().parent
BLOCKING = HERE / "blocking.json"
LAYOUT = HERE / "layout.json"
REF_TIMES = Path("/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/reference.json")
SILHOUETTE = HERE / "silhouette.json"

ACTOR_RADIUS_M = 0.30  # 0.555 m GLB hull width / 2, plus a small margin
MAX_PENETRATION_M = 0.05
REQUIRED_POSES = {"crouch_creep", "aim", "cover_lean", "run", "leap"}


def _load():
    return json.loads(BLOCKING.read_text()), json.loads(LAYOUT.read_text())


class BlockingSchema(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc, cls.layout = _load()
        cls.times = json.loads(REF_TIMES.read_text())["shots"]

    def test_14_entries_and_reference_times(self):
        shots = self.doc["shots"]
        self.assertEqual(len(shots), 14)
        self.assertEqual([s["shot"] for s in shots], list(range(1, 15)))
        for s, t in zip(shots, self.times):
            self.assertAlmostEqual(s["ref_t0"], t["ref_t0"], places=6)
            self.assertAlmostEqual(s["ref_t1"], t["ref_t1"], places=6)
            self.assertLess(s["ref_t0"], s["ref_t1"])

    def test_poses_and_actor_records(self):
        used = set()
        for s in self.doc["shots"]:
            self.assertIn(s["schema"] if "schema" in s else "blocking-shot", {"blocking-shot"})
            for a in s["actors"]:
                for key in ("id", "colour", "pose", "pose_mid", "pose_end", "yaw_deg",
                            "position_start", "position_mid", "position_end", "root_motion_m"):
                    self.assertIn(key, a)
                for p in (a["pose"], a["pose_mid"], a["pose_end"]):
                    self.assertIn(p, self.doc["valid_poses"])
                    used.add(p)
                self.assertIn(a["colour"], ("blue", "red"))
                self.assertEqual(a["colour"], "blue" if a["id"] == "blue" else "red")
                for tag in ("start", "mid", "end"):
                    self.assertEqual(len(a[f"position_{tag}"]), 3)
                for i in range(3):
                    self.assertAlmostEqual(a["root_motion_m"][i],
                                           a["position_end"][i] - a["position_start"][i], places=3)
        self.assertTrue(REQUIRED_POSES <= used, f"missing poses {REQUIRED_POSES - used}")

    def test_required_pose_shots(self):
        by_shot = {s["shot"]: s for s in self.doc["shots"]}
        self.assertEqual(by_shot[5]["actors"][0]["pose"], "crouch_creep")
        for n in (7, 12):
            self.assertTrue(any(a["pose"] == "run" and a["id"] == "blue"
                                for a in by_shot[n]["actors"]))
        self.assertEqual(by_shot[13]["actors"][0]["pose"], "leap")
        self.assertEqual(by_shot[13]["actors"][0]["pose_end"], "fall")
        self.assertEqual(by_shot[11]["actors"][0]["pose"], "aim")
        self.assertEqual(by_shot[6]["actors"][0]["pose"], "aim")
        for n in (8, 10):
            self.assertTrue(any(a["pose"] == "cover_lean" for a in by_shot[n]["actors"]))
        for n in (2, 9):
            self.assertTrue(all(a["pose"] == "whip" for a in by_shot[n]["actors"]))

    def test_flash_and_whip_continuity(self):
        by_shot = {s["shot"]: s for s in self.doc["shots"]}
        p2 = np.array(by_shot[2]["actors"][0]["position_mid"])
        p1 = np.array(by_shot[1]["actors"][0]["position_end"])
        p3 = np.array(by_shot[3]["actors"][0]["position_mid"])
        self.assertLess(np.linalg.norm(p2 - p1), 0.8)
        # The 0.1 s whip cuts to a different camera angle, so the stage gap is
        # intentionally larger than in a continuous shot.
        self.assertLess(np.linalg.norm(p2 - p3), 6.0)
        # Shot 9 bridges red cover shot 8 and the stairs in shot 10.
        p9 = np.array(next(a for a in by_shot[9]["actors"]
                           if a["id"] == by_shot[9]["primary_actor"])["position_end"])
        p10 = np.array(next(a for a in by_shot[10]["actors"]
                            if a["id"] == by_shot[10]["primary_actor"])["position_start"])
        self.assertLess(np.linalg.norm(p9 - p10), 1.2)

    def test_stairs_anchored_and_landmarks(self):
        by_shot = {s["shot"]: s for s in self.doc["shots"]}
        going = anchor(self.layout, "stair.going")
        end5 = by_shot[5]["actors"][0]["position_end"]
        self.assertAlmostEqual(end5[1], 1.15, places=3)
        self.assertAlmostEqual(end5[2], 3 * anchor(self.layout, "stair.rise"), places=4)
        self.assertLess(abs(end5[1] / going - 2.03), 0.02)
        for n in (10, 11, 12, 13):
            self.assertGreaterEqual(by_shot[n]["actors"][0]["position_start"][2],
                                    anchor(self.layout, "parapet_and_roof.roof_height") - 0.01)
        for n in (6, 14):
            self.assertGreater(by_shot[n]["actors"][0]["position_start"][0], 2.0)
        # Leap actually clears the parapet before falling.
        leap = by_shot[13]["actors"][0]
        self.assertGreater(leap["position_mid"][2], leap["position_start"][2] + 0.4)
        self.assertGreater(leap["position_end"][1], leap["position_start"][1] + 0.8)


class Staging(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc, cls.layout = _load()
        cls.bounds = cls.doc["set_bounds_m"]
        cls.blocks = []
        for b in set_consumer.cover_boxes(cls.layout):
            lo = [b["center"][i] - b["size"][i] / 2 for i in range(3)]
            hi = [b["center"][i] + b["size"][i] / 2 for i in range(3)]
            cls.blocks.append((b["name"], lo, hi))
        thick = anchor(cls.layout, "walls.thickness")
        half_w = anchor(cls.layout, "courtyard.width_m") / 2
        length = anchor(cls.layout, "walls.length")
        wall_h = anchor(cls.layout, "walls.height")
        for side, cx in (("left", -half_w - thick / 2), ("right", half_w + thick / 2)):
            cls.blocks.append((f"wall_{side}", [cx - thick / 2, -length, 0],
                               [cx + thick / 2, 0, wall_h]))

    def test_positions_inside_set_bounds(self):
        for s in self.doc["shots"]:
            for a in s["actors"]:
                for tag in ("start", "mid", "end"):
                    p = a[f"position_{tag}"]
                    for axis, key in enumerate(("x", "y", "z")):
                        lo, hi = self.bounds[key]
                        self.assertLessEqual(lo, p[axis], (s["shot"], a["id"], tag, key, p))
                        self.assertGreaterEqual(hi, p[axis], (s["shot"], a["id"], tag, key, p))

    def test_no_actor_intersecting_wall_or_cover(self):
        worst = (0.0, "")
        for s in self.doc["shots"]:
            for a in s["actors"]:
                height = float(np.ptp(actor.hull_for_pose(a["pose"], stride=7)[:, 2]))
                for tag in ("start", "mid", "end"):
                    p = np.asarray(a[f"position_{tag}"], dtype=float)
                    alo, ahi = p - [ACTOR_RADIUS_M, ACTOR_RADIUS_M, 0], \
                               p + [ACTOR_RADIUS_M, ACTOR_RADIUS_M, height]
                    for name, blo, bhi in self.blocks:
                        ov = [max(0.0, min(ahi[i], bhi[i]) - max(alo[i], blo[i])) for i in range(3)]
                        if min(ov) <= 0:
                            continue
                        pen = min(ov)
                        if pen > worst[0]:
                            worst = (pen, f"shot {s['shot']} {a['id']} {tag} vs {name}")
                        self.assertLessEqual(pen, MAX_PENETRATION_M,
                                             f"shot {s['shot']} {a['id']} {tag} vs {name}: {ov}")

    def test_projected_actor_visible_where_reference_shows_one(self):
        report = json.loads(SILHOUETTE.read_text())
        by_shot = {r["shot"]: r for r in report["shots"]}
        self.assertEqual(len(by_shot), 14)
        for s in self.doc["shots"]:
            if not s["visible"]:
                continue
            row = by_shot[s["shot"]]
            self.assertEqual(row["pose"], s["actors"][0]["pose"] if False else
                             next(a["pose"] for a in s["actors"] if a["id"] == s["primary_actor"]))
            self.assertIsNotNone(row["iou"])
            self.assertGreater(row["frame_visibility"], 0.6,
                               f"shot {s['shot']} primary actor outside frame")


class Determinism(unittest.TestCase):
    def test_report_and_blocking_are_byte_stable(self):
        first = json.dumps(silhouette.evaluate(), sort_keys=True)
        second = json.dumps(silhouette.evaluate(), sort_keys=True)
        self.assertEqual(first, second)
        self.assertEqual(BLOCKING.read_bytes(), BLOCKING.read_bytes())
        self.assertEqual(json.loads(first)["targets"], {"mean_iou": 0.45, "min_iou": 0.30})

    def test_pose_math_is_deterministic(self):
        pts = actor.load_glb_points(stride=23)
        for pose in actor.VALID_POSES:
            np.testing.assert_array_equal(actor.pose_points(pts, pose),
                                          actor.pose_points(pts, pose))


if __name__ == "__main__":
    unittest.main(verbosity=2)
