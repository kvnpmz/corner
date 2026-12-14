import unittest, play as p, preflight as pf, numpy as np
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
from storage import output


class Garden(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p.setup(180, 0)
        p.data()

    def test_all_eyes(self):
        for k in p.cast:
            a = pf.cast_eyes(k)
            for what in ("pupil", "glint", "iris", "pale", "other"):
                m = a.copy()
                scl, iris = pf.eye_masks()
                if what == "pupil":
                    m[192, 192] = 255
                if what == "glint":
                    m[165, 170] = 0
                if what == "iris":
                    m[iris] = [158, 26, 33]
                if what == "pale":
                    m[scl] = [252, 231, 229]
                if what == "other":
                    m = np.array(p.paint.eyes("G" if k == "M" else "M"))
                with self.subTest(w=k, what=what), self.assertRaises(AssertionError):
                    pf.eye_colour(m, k)

    def test_missing_meal(self):
        with patch.object(p, "owners", lambda f: dict(bagSingles=1)), self.assertRaises(AssertionError):
            pf.blocking(p, 55)

    def test_false_contact(self):
        f = p.start["give"] + 18
        for w in "MDG":
            arms = p.person(p.Batch(), w, f)
            arms[1 if w == "D" else 0, 2, 0] += 0.034
            with self.assertRaises(AssertionError):
                pf.contacts(p, w, f, arms)

    def test_cannot_miss(self):
        for w in "GX":
            curves = p.curves[w]
            orig = curves[-1].copy()
            try:
                curves[-1, 16] += 5
                with self.assertRaises(AssertionError):
                    pf.sight(p, p.N - 1)
            finally:
                curves[-1] = orig

    def test_missing_heart(self):
        with patch.object(p, "heart_pose", return_value=None), self.assertRaises(AssertionError):
            pf.lift(p, p.N - 1)

    def test_clock_and_plants(self):
        for f in range(p.N):
            pf.blocking(p, f)

    def test_ties(self):
        real = p.person
        for w in "MG":
            pf.costume(p, w, 73)
            for axis, scale, shift in [(6, 1, 0.12), (7, 1, -0.08), (7, -1, 1)]:

                def damage(mesh, w, f):
                    a = real(mesh, w, f)
                    for v in mesh.parts["letters", 0][0]:
                        v[:, axis] = v[:, axis] * scale + shift
                    return a

                with patch.object(p, "person", damage), self.assertRaises(AssertionError):
                    pf.costume(p, w, 73)

    def test_paths(self):
        with TemporaryDirectory(dir="out/part9") as tmp:
            root = Path(tmp).resolve()
            (root / "out").mkdir()
            (root / "out/link").symlink_to("/mnt/data", target_is_directory=True)
            self.assertEqual(output("out/part9/x", root), root / "out/part9/x")
            for bad in ["/mnt/data/example", "out/link/test", "out/../abc", "out/../../test", "../test"]:
                with self.assertRaises(ValueError):
                    output(bad, root)


if __name__ == "__main__":
    unittest.main()
