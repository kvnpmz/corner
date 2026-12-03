#!/usr/bin/env python3
"""Schema + consumer tests for the shared dimensional contract (stdlib only)."""
from __future__ import annotations

import ast
import copy
import json
import unittest
from pathlib import Path

import actor_consumer
import camera_consumer
import layout_schema
import set_consumer

HERE = Path(__file__).resolve().parent
CONSUMERS = ("set_consumer.py", "actor_consumer.py", "camera_consumer.py")
STRUCTURAL_CONSTANTS = {0, 1, 2, 0.5, -1}


def bump(doc: dict, dotted: str, factor: float = 1.1) -> dict:
    out = copy.deepcopy(doc)
    node = out
    parts = dotted.split(".")
    for p in parts[:-1]:
        node = node[p]
    v = node[parts[-1]]["value"]
    node[parts[-1]]["value"] = [x * factor for x in v] if isinstance(v, list) else v * factor
    return out


class LayoutContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = layout_schema.load_layout()
        cls.raw = json.loads((HERE / "layout.json").read_text())

    def test_all_anchors_present_numeric_and_in_range(self):
        self.assertEqual(layout_schema.validate(self.doc), [])

    def test_every_anchor_has_provenance(self):
        def walk(node, dotted=""):
            if isinstance(node, dict):
                if "value" in node and "unit" in node:
                    self.assertTrue(node.get("sources"), dotted)
                    self.assertTrue(node.get("derivation"), dotted)
                    for s in node["sources"]:
                        self.assertTrue(set(("path", "sha256", "field")) <= s.keys(), dotted)
                for k, v in node.items():
                    walk(v, f"{dotted}.{k}" if dotted else k)
        walk(self.doc)

    def test_mislabeled_nosing_and_stringer_fail_loudly(self):
        bad = copy.deepcopy(self.doc)
        bad["stair"]["nosing_overhang"]["value"] = 0.506429  # old 25 px mislabel
        errors = layout_schema.validate(bad)
        self.assertTrue(any("nosing_overhang" in e for e in errors), errors)
        bad2 = copy.deepcopy(self.doc)
        bad2["stair"]["stringer_thickness"]["value"] = 0.810286  # old 40 px mislabel
        errors2 = layout_schema.validate(bad2)
        self.assertTrue(any("stringer_thickness" in e for e in errors2), errors2)

    def test_recorded_ratio_and_plausibility(self):
        a = layout_schema.anchor
        self.assertAlmostEqual(a(self.doc, "stair.rise_over_going"), 42 / 28, places=6)
        self.assertAlmostEqual(a(self.doc, "stair.rise_over_going"),
                               a(self.doc, "stair.rise") / a(self.doc, "stair.going"), places=6)
        self.assertLess(a(self.doc, "stair.nosing_overhang"), 0.2 * a(self.doc, "stair.going"))
        self.assertGreaterEqual(a(self.doc, "stair.tread_depth"), 0.25 * a(self.doc, "actor.scale"))
        self.assertLess(a(self.doc, "stair.stringer_thickness"), a(self.doc, "stair.width"))
        self.assertGreaterEqual(a(self.doc, "upper_landing.depth_m"), a(self.doc, "stair.going"))
        self.assertGreaterEqual(a(self.doc, "lower_landing.depth_m"), a(self.doc, "stair.going"))
        self.assertLess(a(self.doc, "alcove.opening_height"), a(self.doc, "walls.height"))

    def test_consumers_do_not_duplicate_anchor_literals(self):
        forbidden = set()
        for path in layout_schema.ANCHORS:
            v = layout_schema.anchor(self.doc, path)
            for x in (v if isinstance(v, list) else [v]):
                if isinstance(x, (int, float)) and x not in STRUCTURAL_CONSTANTS:
                    forbidden.add(round(float(x), 6))
        for name in CONSUMERS:
            tree = ast.parse((HERE / name).read_text())
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                    self.assertNotIn(round(float(node.value), 6), forbidden,
                                     f"{name}: duplicated anchor literal {node.value}")

    def test_set_consumer_reads_layout(self):
        base = set_consumer.stair_boxes(self.doc)
        self.assertEqual(len(base), int(layout_schema.anchor(self.doc, "stair.tread_count")) * 2 + 2)
        self.assertEqual(len(set_consumer.cover_boxes(self.doc)), 4)
        self.assertNotEqual(base, set_consumer.stair_boxes(bump(self.doc, "stair.rise")))
        self.assertNotEqual(set_consumer.cover_boxes(self.doc),
                            set_consumer.cover_boxes(bump(self.doc, "cover_blocks.shot_08.width_m")))
        self.assertNotEqual(set_consumer.sun_vector(self.doc), set_consumer.sun_vector(bump(self.doc, "sun.azimuth_deg")))
        self.assertNotEqual(set_consumer.sky_grid(self.doc), set_consumer.sky_grid(bump(self.doc, "sky_lattice.step")))
        self.assertNotEqual(set_consumer.alcove(self.doc), set_consumer.alcove(bump(self.doc, "alcove.opening_width")))

    def test_actor_consumer_reads_layout(self):
        base = actor_consumer.actor_spec(self.doc)
        self.assertEqual(base["scale"], layout_schema.anchor(self.doc, "actor.scale"))
        self.assertNotEqual(base, actor_consumer.actor_spec(bump(self.doc, "actor.scale")))
        self.assertNotEqual(base, actor_consumer.actor_spec(bump(self.doc, "stair.rise")))
        self.assertNotEqual(actor_consumer.pose_anchor(self.doc, 8),
                            actor_consumer.pose_anchor(bump(self.doc, "cover_blocks.shot_08.centre_nx"), 8))

    def test_camera_consumer_reads_layout(self):
        base = camera_consumer.intrinsics(self.doc)
        self.assertEqual(base["resolution"], [layout_schema.anchor(self.doc, "frame.width"),
                                              layout_schema.anchor(self.doc, "frame.height")])
        self.assertNotEqual(base, camera_consumer.intrinsics(bump(self.doc, "frame.width")))
        self.assertNotEqual(camera_consumer.base_orientation(self.doc),
                            camera_consumer.base_orientation(bump(self.doc, "source_facts.camera_yaw_deg")))
        self.assertNotEqual(camera_consumer.shot_focus(self.doc, 10),
                            camera_consumer.shot_focus(bump(self.doc, "cover_blocks.shot_10.centre_nx"), 10))


if __name__ == "__main__":
    unittest.main(verbosity=2)
