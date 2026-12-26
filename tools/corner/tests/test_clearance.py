"""The shared clearance sweep: every visible figure, declared crossings and readable failures."""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT), str(PROJECT.parent / "tools/corner")]

import mesh_checks as check
from common import engine_context
from ensemble import marv, perform, women
from model import Mesh

with engine_context():
    import directed
    import production
    import render_cut


def box(centre, size):
    m = Mesh()
    m.box(centre, size, "ffffff")
    return m


def studio(frames=6, bad=()):
    """A tiny directed player. Frames in bad open M's collar and sink both pairs of shoes."""
    cast = {k: mod.cast(k, {"eye": "eye" + k, "bind": {}}) for k, mod in [("M", marv), ("F", women)]}
    cast["P"] = SimpleNamespace(design={})

    def person(k, f):
        p = perform.pose(perform.row(y=0.94, seat=0, lx=0.2, ly=0.85, rx=-0.2, ry=0.85), f)
        m = Mesh()
        cast[k].build(m, p)
        (marv if k == "M" else women).dress(m, cast[k], p)
        if f in bad:
            maps = cast[k].design["maps"]
            if k == "M":
                m.batches[maps["band"]][0][:, 0] += 0.004
            for v in m.batches[maps["shoes"]]:
                v[:, 1] -= 0.5
        return p, m

    visible = ["MF" if f % 2 else "F" for f in range(frames)]
    return SimpleNamespace(N=frames, cut=[{"visible": list(v)} for v in visible], person=person, cast=cast,
                           make_cast=lambda reuse_maps=False: None)


def poke(f, people):
    wall = box([0, 0, 0], [1, 1, 1])
    depth = 0.003 if f in (1, 2) else -0.001
    yield "M hand", box([0.55 - depth, 0, 0], [0.1, 0.1, 0.1]), "wall", wall


class Depth(unittest.TestCase):
    def test_shoe_contact_tolerance_in_metres(self):
        play = studio(frames=1)
        sole = check.audit(play, strict=False)["F"]["worst"]["sole"][0]
        for depth in (0.001, 0.002):
            check.audit(play, floor=sole + depth)
            result = check.sweep(play, floor=sole + depth, processes=1)
            summary = check.summary(result)
            self.assertFalse(summary["findings"])
            self.assertIn("below the floor", summary["headline"])
        with self.assertRaisesRegex(check.Clearance, "shoes and floor"):
            check.audit(play, floor=sole + 0.0021)

    def test_depth_follows_the_overlap_not_the_mesh_size(self):
        wall = box([0, 0, 0], [1, 1, 1])
        for depth in (0.0005, 0.003, 0.02, 0.08):
            hit = check.penetration(wall, box([0.55 - depth, 0, 0], [0.1, 0.1, 0.1]))
            self.assertAlmostEqual(hit["depth"], depth, places=6)
            self.assertEqual(hit["measured"], "vertex")
            self.assertGreater(hit["count"], 0)
        self.assertIsNone(check.penetration(wall, box([0.6, 0, 0], [0.1, 0.1, 0.1])))
        self.assertIsNone(check.penetration(wall, box([0.1, 0, 0], [0.1, 0.1, 0.1])))
        pole = box([0, 0, 0], [0.02, 2, 0.02])
        hit = check.penetration(box([0, 0, 0], [0.4, 0.5, 0.4]), pole)
        self.assertAlmostEqual(hit["depth"], 0.19, places=5)

    def test_closest_points_match_a_dense_search(self):
        rng = np.random.default_rng(3)
        points, tris = rng.normal(size=(40, 3)), rng.normal(size=(40, 3, 3))
        found = np.linalg.norm(points - check._closest(points, tris), axis=1)
        u, v = np.meshgrid(np.linspace(0, 1, 301), np.linspace(0, 1, 301))
        keep = u + v <= 1
        u, v = u[keep], v[keep]
        for p, t, d in zip(points, tris, found):
            grid = t[0] + u[:, None] * (t[1] - t[0]) + v[:, None] * (t[2] - t[0])
            self.assertLessEqual(d, np.linalg.norm(grid - p, axis=1).min() + 1e-12)

    def test_separate_names_the_frame_label_and_depth(self):
        wall = box([0, 0, 0], [1, 1, 1])
        with self.assertRaisesRegex(AssertionError, r"frame 812 hand and tin: overlap 4.0 mm, \d+ edge crossings"):
            check.separate(wall, box([0.546, 0, 0], [0.1, 0.1, 0.1]), 812, "hand and tin")
        with self.assertRaisesRegex(AssertionError, "frame 3 lid: empty mesh"):
            check.separate(wall, [], 3, "lid")
        check.separate(wall, box([0.6, 0, 0], [0.1, 0.1, 0.1]), 0, "clear")


class Sweep(unittest.TestCase):
    def test_every_frame_with_grouped_frames_meshes_and_depth(self):
        play = studio(bad=(3,))
        report = check.sweep(play, crossings=poke, processes=1)
        self.assertEqual(report["frames"], 6)
        self.assertEqual(report["figures"]["F"]["frames"], 6)
        self.assertEqual(report["figures"]["M"]["frames"], 3)
        self.assertEqual(report["pairs"], 6)
        self.assertEqual(report["skipped"], {"P": "no ensemble costume maps"})
        self.assertEqual(report["visible"], {"F": [[0, 5]], "M": [[1, 1], [3, 3], [5, 5]]})
        self.assertEqual(report["figures"]["M"]["on"], [[1, 1], [3, 3], [5, 5]])
        self.assertEqual(report["declared"], [dict(first="M hand", second="wall", on=[[0, 5]], allow=[0, 0])])
        self.assertEqual(report["floor"], 0)
        lines = check.findings(report)
        self.assertEqual(len(lines), 4, lines)
        self.assertRegex(lines[0], r"^frames 1-2: M hand and wall overlap 3.0 mm, \d+ edge crossings, deepest at")
        self.assertIn("worst at 1", lines[0])
        joined = "\n".join(lines)
        self.assertIn("frame 3 M costume join: head and collar or cuff and hem open", joined)
        self.assertIn("frame 3 F shoes and floor: sole", joined)
        self.assertIn("frame 3 M shoes and floor: sole", joined)
        with self.assertRaisesRegex(check.Clearance, r"4 clearance problems\nframes 1-2: M hand and wall overlap"):
            check.require(report)
        record = check.summary(report)
        json.dumps(record, allow_nan=False)
        self.assertEqual(record["findings"], lines)
        self.assertIn("skipped P (no ensemble costume maps)", record["headline"])

    def test_declared_floor_and_unaudited_figures(self):
        play = studio(bad=(3,))
        report = check.sweep(play, floor=lambda k, f, xyz: -0.6 if f == 3 else 0.0, skip={"M": "custom tests"},
                             processes=1)
        self.assertNotIn("M", report["figures"])
        self.assertEqual(check.findings(report), [])
        self.assertIn("M (custom tests)", check.headline(report))
        check.require(report)

    def test_forked_workers_match_one_process(self):
        # The test runner may already have native BLAS threads. Start this
        # comparison in the same single-threaded environment as the wrapper.
        subprocess.run([sys.executable, "-B", "-c",
                        "from test_clearance import Sweep; Sweep().compare_workers()"],
                       cwd=Path(__file__).parent, env=dict(os.environ, OPENBLAS_NUM_THREADS="1"), check=True)

    def compare_workers(self):
        play = studio(frames=20, bad=(5, 6, 13))
        one = check.sweep(play, crossings=poke, processes=1)
        two = check.sweep(play, crossings=poke, processes=2)
        self.assertEqual(two["workers"], 2)
        self.assertEqual(one["problems"], two["problems"])
        for key in ("figures", "visible", "declared"):
            self.assertEqual(one[key], two[key])
        self.assertEqual(check.findings(one), check.findings(two))

    def test_a_declared_grip_fails_only_past_its_allowance(self):
        def grip(f, people):
            depth = 0.006 if f == 1 else 0.002
            yield "M hand", box([0.55 - depth, 0, 0], [0.1, 0.1, 0.1]), "glass", box([0, 0, 0], [1, 1, 1]), 0.004

        report = check.sweep(studio(frames=3), crossings=grip, processes=1)
        self.assertEqual(report["pairs"], 3)
        lines = check.findings(report)
        self.assertEqual(len(lines), 1, lines)
        self.assertRegex(lines[0], r"^frame 1: M hand and glass overlap 6.0 mm, \d+ edge crossings, deepest at "
                                   r"\(.+\), over the 4.0 mm allowed$")

    def test_a_flickering_contact_is_one_case_with_every_stretch(self):
        def flicker(f, people):
            depth = {0: 0.002, 2: 0.005, 3: 0.003}.get(f, -0.001)
            yield "M hand", box([0.55 - depth, 0, 0], [0.1, 0.1, 0.1]), "glass", box([0, 0, 0], [1, 1, 1])

        report = check.sweep(studio(frames=6), crossings=flicker, processes=1)
        self.assertEqual(len(check.findings(report)), 2)
        case, = check.cases(report)
        self.assertEqual((case["on"], case["worst"]), ([[0, 0], [2, 3]], 2))
        self.assertAlmostEqual(case["value"], 0.005, places=6)
        self.assertRegex(case["text"], r"^frames 0-3: M hand and glass overlap 5.0 mm, .+, worst at 2, in 2 stretches$")

    def test_empty_declared_mesh_is_a_problem(self):
        def none(f, people):
            yield "M hands", [], "glass", box([0, 0, 0], [0.1, 0.1, 0.1])

        lines = check.findings(check.sweep(studio(frames=2), crossings=none, processes=1))
        self.assertEqual(lines, ["frames 0-1 M hands and glass: declared mesh M hands is empty"])

    def test_hands_are_the_two_tagged_skin_batches(self):
        play = studio(frames=1)
        pose, mesh = play.person("F", 0)
        found = check.hands(mesh, play.cast["F"])
        self.assertEqual(len(found), 2)
        self.assertTrue(all(np.all(v[:, 11] == 5) and v.shape[1] == 12 for v in found))
        with self.assertRaisesRegex(ValueError, "expected two hands"):
            check.hands(Mesh(), play.cast["F"])


class Gates(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(contextlib.chdir(stack.enter_context(tempfile.TemporaryDirectory())))
        Path("episodes/part18/checks").mkdir(parents=True)
        self.craft = types.SimpleNamespace()
        stack.enter_context(patch.dict(sys.modules, craft=self.craft))
        Path("episodes/part18/direction.json").write_text("{}\n")
        self.direction = directed.digest(b"{}\n")
        stack.enter_context(patch.object(check, "workers", return_value=1))
        self.out = stack.enter_context(contextlib.redirect_stdout(io.StringIO()))

    def test_production_gates_publish_the_sweep_and_pass(self):
        self.craft.FLOOR = 0.0
        production.clearance(studio())
        record = json.loads(Path("episodes/part18/checks/clearance.json").read_text())
        self.assertEqual(record["direction"], self.direction)
        self.assertEqual(record["findings"], [])
        self.assertIn("PASS clearance 9 figure frames over 6 frames", self.out.getvalue())
        render_cut.clearance()
        self.assertEqual(self.out.getvalue().count("PASS clearance"), 2)
        self.assertNotIn("WARN", self.out.getvalue())

    def test_people_nobody_measures_need_a_reason_or_a_test_that_runs(self):
        play = studio()
        for row in play.cut:
            row["visible"].append("P")
        play.person = (lambda real: lambda k, f: (None, None) if k == "P" else real(k, f))(play.person)
        production.clearance(play)
        self.assertIn("WARN P is on screen and nothing measures their feet and seams.", self.out.getvalue())
        self.craft.UNAUDITED = {"P": "see test_pipe.py"}
        production.clearance(play)
        self.assertIn("WARN craft.UNAUDITED leaves P to test_pipe, and there is no test_pipe.py", self.out.getvalue())
        Path("episodes/part18/test_pipe.py").touch()
        self.out.truncate(0)
        production.clearance(play)
        self.craft.UNAUDITED = {"P": "a hologram without feet"}
        production.clearance(play)
        self.assertNotIn("WARN", self.out.getvalue())

    def test_production_gates_fail_with_frames_meshes_and_depth(self):
        self.craft.crossings = poke
        self.craft.UNAUDITED = {"F": "own test"}
        with self.assertRaisesRegex(ValueError, "clearance found 1 problem\\."):
            production.clearance(studio())
        self.assertRegex(self.out.getvalue(), r"FAIL clearance frames 1-2: M hand and wall overlap 3.0 mm")
        record = json.loads(Path("episodes/part18/checks/clearance.json").read_text())
        self.assertEqual(record["skipped"]["F"], "own test")
        with self.assertRaisesRegex(ValueError, "clearance found 1 problem, see checks/clearance.json"):
            render_cut.clearance()

    def test_workprint_repeats_only_a_current_headline(self):
        Path("episodes/part18/checks/clearance.json").write_text(json.dumps({"direction": "old", "headline": "x"}))
        render_cut.clearance()
        Path("episodes/part18/checks/clearance.json").write_text("{")
        render_cut.clearance()
        Path("episodes/part18/checks/clearance.json").unlink()
        render_cut.clearance()
        self.assertEqual(self.out.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
