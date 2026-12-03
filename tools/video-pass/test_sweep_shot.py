#!/usr/bin/env python3
"""Unit tests for sweep_shot (no Blender, no gate, no reference frames)."""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import sweep_shot as sw


class CandidatesTest(unittest.TestCase):
    def test_list_and_wrapper_forms(self):
        self.assertEqual(sw.candidate_list([{}, {"a": 1}]), [{}, {"a": 1}])
        self.assertEqual(sw.candidate_list({"candidates": [{"x": 1}]}),
                         [{"x": 1}])

    def test_rejects_unknown_shape(self):
        with self.assertRaises(SystemExit):
            sw.candidate_list({"shots": []})

    def test_scalar_entries_become_named(self):
        self.assertEqual(sw.candidate_list(["closer"]), [{"$name": "closer"}])


class ApplyCandidateTest(unittest.TestCase):
    def scene(self):
        return {"id": "c13", "camera": {"az": 1.0, "rad": 4.0,
                                        "keys": {"yaw": [1, 0, -1]}},
                "actor_states": {"blue": {"at": [0, 0, 0],
                                          "keys": {"move": [[0, 0, 0]]}}},
                "props": ["a", "b"]}

    def test_deep_merge_keeps_siblings(self):
        base = self.scene()
        out = sw.apply_candidate(base, {"camera": {"rad": 3.5}})
        self.assertEqual(out["camera"]["rad"], 3.5)
        self.assertEqual(out["camera"]["az"], 1.0)
        self.assertEqual(out["camera"]["keys"]["yaw"], [1, 0, -1])
        self.assertEqual(base, self.scene())

    def test_reserved_keys_are_not_merged(self):
        out = sw.apply_candidate(self.scene(), {"$name": "x", "$clear": [],
                                                "camera": {"az": 2.0}})
        self.assertNotIn("$name", out)
        self.assertEqual(out["camera"]["az"], 2.0)

    def test_clear_drops_dotted_path(self):
        base = self.scene()
        out = sw.apply_candidate(base, {"$clear": ["camera.keys",
                                                   "actor_states.blue.keys"],
                                        "camera": {"rad": 3.0}})
        self.assertNotIn("keys", out["camera"])
        self.assertNotIn("keys", out["actor_states"]["blue"])
        self.assertEqual(out["camera"]["rad"], 3.0)
        self.assertIn("keys", base["camera"])

    def test_clear_of_missing_path_is_harmless(self):
        out = sw.apply_candidate(self.scene(), {"$clear": ["nope.deep.path"]})
        self.assertEqual(out, self.scene())

    def test_merge_does_not_alias_override(self):
        cand = {"camera": {"keys": {"yaw": [2, 2, 2]}}}
        out = sw.apply_candidate(self.scene(), cand)
        out["camera"]["keys"]["yaw"][0] = 99
        self.assertEqual(cand["camera"]["keys"]["yaw"], [2, 2, 2])


class CacheKeyTest(unittest.TestCase):
    def test_key_is_stable_and_sensitive(self):
        scene = {"a": 1, "b": {"c": [1, 2]}}
        reordered = {"b": {"c": [1, 2]}, "a": 1}
        k = sw.cache_key(scene, 1.234, "glb", "ren")
        self.assertEqual(k, sw.cache_key(copy.deepcopy(reordered), 1.234,
                                         "glb", "ren"))
        self.assertNotEqual(k, sw.cache_key(scene, 1.235, "glb", "ren"))
        self.assertNotEqual(k, sw.cache_key(scene, 1.234, "glb2", "ren"))
        self.assertNotEqual(k, sw.cache_key(scene, 1.234, "glb", "ren2"))
        self.assertNotEqual(k, sw.cache_key({"a": 2}, 1.234, "glb", "ren"))

    def test_key_ignores_scene_key_order_at_depth(self):
        a = {"camera": {"az": 1.0, "rad": 4.0}}
        b = {"camera": {"rad": 4.0, "az": 1.0}}
        self.assertEqual(sw.cache_key(a, 0.5, "g", "r"),
                         sw.cache_key(b, 0.5, "g", "r"))


class MergeBaseTest(unittest.TestCase):
    def test_known_keys_only(self):
        job = {"scenes": [{"id": "c13", "camera": {"az": 1.0, "fov": 39.0,
                                                   "at": [0, 0, 0]}},
                          {"id": "c14", "camera": {"az": 1.3}}]}
        out = sw.merge_base(job, {"c13": {"az": 1.4, "rad": 3.1,
                                          "at": [1, 2, 3], "spam": 5}})
        cam = out["scenes"][0]["camera"]
        self.assertEqual(cam["az"], 1.4)
        self.assertEqual(cam["rad"], 3.1)
        self.assertEqual(cam["at"], [1, 2, 3])
        self.assertEqual(cam["fov"], 39.0)
        self.assertNotIn("spam", cam)
        self.assertEqual(out["scenes"][1]["camera"]["az"], 1.3)
        self.assertEqual(job["scenes"][0]["camera"]["az"], 1.0)


class RankTest(unittest.TestCase):
    def test_hits_then_ssim_then_index(self):
        rows = [
            {"index": 0, "hits": 4, "score": 0.667, "ssim": [0.8, 0.8, 0.8]},
            {"index": 1, "hits": 5, "score": 0.833, "ssim": [0.7, 0.7, 0.7]},
            {"index": 2, "hits": 4, "score": 0.667, "ssim": [0.9, 0.9, 0.9]},
        ]
        out = sw.rank_rows(rows, 0.833)
        self.assertEqual([r["index"] for r in out], [1, 2, 0])
        self.assertEqual([r["rank"] for r in out], [1, 2, 3])
        self.assertEqual([r["pass"] for r in out], [True, False, False])

    def test_threshold_is_inclusive(self):
        rows = [{"index": 0, "hits": 5, "score": 0.8333, "ssim": [0, 0, 0]}]
        self.assertTrue(sw.rank_rows(rows, 0.8333)[0]["pass"])

    def test_unrounded_score_used_for_pass(self):
        rows = [{"index": 0, "hits": 5, "score": 0.833,
                 "raw_score": 5.0 / 6.0, "ssim": [0, 0, 0]}]
        self.assertTrue(sw.rank_rows(
            rows, 0.8333333333333334)[0]["pass"])

    def test_legacy_rows_use_hits_over_checks(self):
        rows = [{"index": 0, "hits": 5, "score": 0.833, "ssim": [0, 0, 0],
                 "deltas": [{"ok": True}] * 6}]
        self.assertTrue(sw.rank_rows(
            rows, 0.8333333333333334)[0]["pass"])


class WorktreeGuardTest(unittest.TestCase):
    def test_inside_is_allowed(self):
        self.assertEqual(sw.inside_worktree(sw.WORKTREE / "tmp" / "t90"),
                         (sw.WORKTREE / "tmp" / "t90").resolve())

    def test_outside_is_refused(self):
        with self.assertRaises(SystemExit):
            sw.inside_worktree(sw.WORKTREE.parent / "elsewhere")


if __name__ == "__main__":
    unittest.main()
