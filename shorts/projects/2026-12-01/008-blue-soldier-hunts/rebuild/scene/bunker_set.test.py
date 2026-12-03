#!/usr/bin/env python3
"""t4 set tests: layout dimensions, detailing, procedural materials, determinism.

Run with: python3 -m unittest discover -s rebuild/scene -p 'bunker_set.test.py'
(also compatible with pytest). No bpy and no reference pixels are required.
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bunker_set  # noqa: E402
import layout_schema  # noqa: E402
import lighting  # noqa: E402
import materials  # noqa: E402

TOL = 0.01  # 1 cm, as required by the t4 brief


class BunkerSetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout = layout_schema.load_layout()
        cls.spec = bunker_set.scene_spec(cls.layout)
        cls.report = bunker_set.summarize(cls.spec)
        cls.by_name = {o["name"]: o for o in cls.spec["objects"]}

    def _a(self, dotted):
        return layout_schema.anchor(self.layout, dotted)

    def _close(self, actual, expected, label):
        self.assertLessEqual(abs(actual - expected), TOL,
                             f"{label}: {actual} != {expected} (tol {TOL})")

    def test_stair_dimensions_against_layout(self):
        count = int(self._a("stair.tread_count"))
        rise, going, width = (self._a(f"stair.{k}") for k in ("rise", "going", "width"))
        nosing, stringer = (self._a(f"stair.{k}") for k in ("nosing_overhang", "stringer_thickness"))
        treads = [self.by_name[f"stair_tread_{i:02d}"] for i in range(count)]
        risers = [self.by_name[f"stair_riser_{i:02d}"] for i in range(count)]
        self.assertEqual(len(treads), count)
        for i, tread in enumerate(treads):
            cx, cy, cz = tread["center"]
            sx, sy, sz = tread["size"]
            self._close(cz + sz / 2, (i + 1) * rise, f"tread {i} top")
            self._close(cy - sy / 2, i * going - nosing, f"tread {i} nosing front")
            self._close(sx, width, f"tread {i} width")
            self._close(sz + 0.0, min(stringer, going * 0.22), f"tread {i} slab")
            self._close(risers[i]["size"][2], rise, f"riser {i} height")
            self._close(risers[i]["center"][1], i * going - 0.032, f"riser {i} plane")
        for side in ("left", "right"):
            prism = self.by_name[f"stair_stringer_{side}"]
            self._close(prism["x1"] - prism["x0"], stringer,
                        f"stringer {side} thickness")
        self.assertGreaterEqual(len({o["detail"] for o in self.spec["objects"]
                                     if o["group"] == "stairs"}), 3)
        self.assertIn("stair_soffit_slab", self.by_name)
        self.assertTrue(any(o["detail"] == "visible tread underside"
                            for o in self.spec["objects"]))

    def test_landings_covers_doorway_roof_dimensions(self):
        for key in ("lower_landing", "upper_landing"):
            ob = self.by_name[f"{key}_slab"]
            self._close(ob["size"][0], self._a(f"{key}.width_m"), f"{key} width")
            self._close(ob["size"][1], self._a(f"{key}.depth_m"), f"{key} depth")
            self._close(ob["center"][2] + ob["size"][2] / 2,
                        self._a(f"{key}.floor_z"), f"{key} top")
        covers = [o for o in self.spec["objects"] if o["group"] == "cover" and
                  o["name"].endswith("_body")]
        self.assertEqual(len(covers), 4)
        specs = {s["name"]: s for s in bunker_set.cover_world_specs(self.layout)}
        for name, spec in specs.items():
            ob = self.by_name[f"{name}_body"]
            self._close(ob["size"][0],
                        self._a(f"cover_blocks.shot_{spec['shot']:02d}.width_m"),
                        f"{name} width anchor from layout")
            self._close(ob["size"][2],
                        self._a(f"cover_blocks.shot_{spec['shot']:02d}.height_m"),
                        f"{name} height anchor from layout")
            self._close(ob["size"][2], spec["size"][2], f"{name} height anchor")
            self.assertLessEqual(ob["bbox"][1], 0.0, f"{name} inside courtyard")
        opening_w, opening_h = (self._a(f"alcove.opening_{k}") for k in ("width", "height"))
        self._close(self.by_name["door_dark_volume"]["size"][1],
                    opening_w - 0.06, "doorway opening width (recess volume)")
        self._close(self.by_name["door_dark_volume"]["size"][2] + 0.04,
                    opening_h, "doorway opening height")
        self._close(self.by_name["door_back_wall"]["center"][0] -
                    self.by_name["door_dark_volume"]["center"][0],
                    self._a("alcove.recess_depth") / 2 + 0.07, "doorway recess depth")
        self._close(self.by_name["door_sill_plate"]["size"][1],
                    opening_w - 0.04, "sill width")
        self._close(self.by_name["door_frame_lintel"]["size"][0],
                    self._a("alcove.recess_depth") * 0.9, "lintel depth")
        self._close(self.by_name["roof_slab"]["center"][2] + self.by_name["roof_slab"]["size"][2] / 2,
                    self._a("parapet_and_roof.roof_height"), "roof top")
        self._close(self.by_name["parapet_front"]["size"][2],
                    self._a("parapet_and_roof.parapet_height"), "parapet height")
        self._close(self.by_name["parapet_coping_front"]["size"][2],
                    self._a("parapet_and_roof.coping_thickness"), "coping thickness")

    def test_detail_is_not_a_single_box(self):
        major = {"stairs": 3, "landings": 3, "walls": 3, "doorway": 3,
                 "parapet": 3, "cover": 3, "courtyard": 3}
        self.assertEqual(set(self.report["objects_by_group"]), set(major))
        for group, minimum in major.items():
            self.assertGreaterEqual(self.report["objects_by_group"][group], minimum + 3, group)
            self.assertGreaterEqual(len(self.report["details_by_group"][group]), minimum, group)
        for prefix in ("stair_tread_", "parapet_", "door_"):
            self.assertGreaterEqual(sum(n.startswith(prefix) for n in self.by_name), 5, prefix)

    def test_material_families_and_procedural_nodes(self):
        materials.assert_material_specs()
        self.assertEqual(materials.FAMILY_HEX["tan"], "C8A76A")
        self.assertEqual(materials.FAMILY_HEX["white_concrete"], "E8E2D2")
        self.assertEqual(materials.FAMILY_HEX["grey_concrete"], "77808A")
        self.assertEqual(self.report["material_count"], len(materials.MATERIAL_SPECS))
        for spec in materials.MATERIAL_SPECS:
            self.assertGreaterEqual(materials.procedural_node_count(spec), 1, spec["name"])
        for spec in materials.MATERIAL_SPECS:
            if spec["family"] in ("tan", "white_concrete", "grey_concrete"):
                self.assertGreaterEqual(materials.procedural_node_count(spec), 3, spec["name"])
        used = {o["material"] for o in self.spec["objects"]}
        self.assertTrue(used <= set(materials.SPEC_BY_NAME), used - set(materials.SPEC_BY_NAME))

    def test_lighting_anchor_and_depth(self):
        spec = lighting.validate_lighting(self.layout)
        expected = lighting.sun_direction(self.layout)
        for got, want in zip(spec["sun"]["direction"], expected):
            self.assertAlmostEqual(got, want, places=9)
        self.assertTrue(spec["sun"]["use_shadow"])
        self.assertLess(spec["world"]["strength"], 0.3)
        sx, sy, sz = spec["shadow_xy"]
        self.assertEqual(sz, 0.0)
        self.assertGreater(sx, 0.0)  # sun from -X casts shadows toward +X
        self.assertLess(sy, 0.0)

    def test_deterministic_counts_and_digest(self):
        first = bunker_set.scene_spec(self.layout)
        second = bunker_set.scene_spec(self.layout)
        self.assertEqual(first["digest"], second["digest"])
        r1, r2 = bunker_set.summarize(first), bunker_set.summarize(second)
        for key in ("object_count", "vertex_count", "face_count", "material_count"):
            self.assertEqual(r1[key], r2[key], key)
        self.assertEqual(len(first["digest"]), 64)

    def test_no_reference_pixel_loading_in_sources(self):
        forbidden = ("bpy.data." + "images", "load" + "_image", "image" + ".load",
                     "video" + ".mp4", "ref/fs-" + "ytP2dzZs",
                     "ShaderNodeTex" + "Image", "Image " + "Texture")
        for name in ("bunker_set.py", "materials.py", "lighting.py"):
            text = (HERE / name).read_text()
            for token in forbidden:
                self.assertNotIn(token, text, f"{name} contains {token}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
