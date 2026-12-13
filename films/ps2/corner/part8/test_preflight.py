"""Exercise the registered rule on actual moving suit meshes, including damaged UVs."""

import unittest
from unittest.mock import patch
from hypothesis import strategies as st
import play
import preflight


class Silk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        play.data()
        play.cast = {w: play.Actor(w) for w in "MG"}

    def check_suit(self):
        strategy, rule = preflight.properties(play, st)["wardrobe.wedding"]
        for f in [0, *preflight.frames(play), play.N - 1]:
            rule(f)

    def test_cast_eye_maps(self):
        import numpy as np
        play.Actor("D")
        sclera, iris = preflight.eye_masks()
        marv = preflight.cast_eyes("M")
        for w in "GD":
            other = preflight.cast_eyes(w)
            self.assertTrue(np.array_equal(other[sclera], marv[sclera]), "different sclera")
            self.assertFalse(np.array_equal(other[iris], marv[iris]), "shared iris")

    def test_palette_midpoint(self):
        import runpy, numpy as np, paint
        baseline = np.array(runpy.run_path("part8/control/paint.py")["eyes"]("M"), dtype=np.int16)
        high = np.array(paint.saturated_eye(), dtype=np.int16)
        actual = preflight.cast_eyes("M").astype(np.int16)
        sclera, iris = preflight.eye_masks()
        self.assertTrue(np.array_equal(actual[sclera], np.rint((baseline + high) / 2).astype(np.int16)[sclera]))
        for wrong, message in ((baseline, "pale sclera"), (high, "red iris")):
            with self.assertRaisesRegex(AssertionError, message):
                preflight.eye_colour(wrong.astype("uint8"), "M")
        for point, colour, message in (((192,192), (255,0,0), "pupil"),
                                        ((165,170), (0,0,0), "catchlight")):
            damaged = actual.astype("uint8")
            damaged[point] = colour
            with self.assertRaisesRegex(AssertionError, message):
                preflight.eye_colour(damaged, "M")

    def test_eye_colour_rule(self):
        import numpy as np
        play.Actor("D")
        sclera, iris = preflight.eye_masks()
        for w in "MGD":
            good = preflight.cast_eyes(w).copy()
            red = good.copy()
            red[iris] = np.array([138, 13, 19])
            with self.assertRaisesRegex(AssertionError, "red iris"):
                preflight.eye_colour(red, w)
            pale = good.copy()
            pale[sclera] = np.array([217, 145, 128])
            with self.assertRaisesRegex(AssertionError, "pale sclera"):
                preflight.eye_colour(pale, w)

    def test_local_storage(self):
        from storage import output
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            folder = base/"out"
            folder.mkdir()
            (folder/"link").symlink_to("/mnt/data",target_is_directory=True)
            self.assertEqual(output("out/part8/example.zip",base),folder/"part8/example.zip")
            for bad in ("/mnt/data/x.zip","out/link/x.zip","out/../../x.zip","../test.zip"):
                with self.assertRaises(ValueError):
                    output(bad,base)

    def test_lane(self):
        for f in range(play.N):
            preflight.blocking(play, f)

    def test_missing_food(self):
        with patch.object(play, "owners", lambda t: dict(singles=2)), self.assertRaises(AssertionError):
            preflight.blocking(play, 0)

    def test_bad_grip(self):
        for w, t in [("G", -290), ("G", -173), ("M", -132), ("M", -89), ("G", 17)]:
            f = play.T("back", t - 33 if t < -77 else t)
            arms = play.person(play.Batch(), w, f)
            arms[1, 2, 0] += 0.025
            with self.assertRaises(AssertionError):
                preflight.contacts(play, w, f, arms)

    def test_live_ties(self):
        self.check_suit()

    def test_damaged_tie(self):
        original = play.person
        for actor in "MG":
            for axis, offset, scale in [(6, 0.12, 1), (7, -0.08, 1), (7, 1, -1), (6, 1, -1)]:

                def damage(mesh, w, f):
                    wrists = original(mesh, w, f)
                    if w == actor:
                        for batch in mesh.parts["letters", 0][0]:
                            batch[:, axis] = offset + scale * batch[:, axis]

                    return wrists

                with (
                    self.subTest(actor=actor, axis=axis, offset=offset),
                    patch.object(play, "person", damage),
                ):
                    with self.assertRaises(AssertionError):
                        self.check_suit()


if __name__ == "__main__":
    unittest.main()
