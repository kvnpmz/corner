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
        play.paintroom()

    def check_suit(self):
        strategy, rule = preflight.properties(play, st)["wardrobe.wedding"]
        for f in [play.start["straight"], play.start["double"] + 6, play.N - 1]:
            rule(f)

    def test_live_ties(self):
        self.check_suit()

    def test_damaged_tie(self):
        original = play.person
        for actor in "MG":
            for axis, offset, scale in [(6, 0.12, 1), (7, -0.08, 1), (7, 1, -1), (6, 1, -1)]:

                def damage(mesh, w, f):
                    original(mesh, w, f)
                    if w == actor:
                        for batch in mesh.parts["letters", 0][0]:
                            batch[:, axis] = offset + scale * batch[:, axis]

                with (
                    self.subTest(actor=actor, axis=axis, offset=offset),
                    patch.object(play, "person", damage),
                ):
                    with self.assertRaises(AssertionError):
                        self.check_suit()


if __name__ == "__main__":
    unittest.main()
