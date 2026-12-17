"""The moved figure code draws the study's man exactly as the study does.

    sh part15/run part15/test_figure.py

For each pose kept by `part15/figure_reference.py`, the study's action goes through
`characters.figure` with the study's own design and scene hooks, and every batch must come
out equal to the study's, vertex for vertex.
"""
import os
import unittest
from pathlib import Path

import numpy as np

import model
from characters import figure
from characters.figure import rig
from model import A, Mesh, ease

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "out/part15/tmp/figure"
assert Path(model.__file__).resolve().parent == Path(os.environ["CORNER_ENGINE"]).resolve()
MUG = A([0.475, 0.766, 0.23])


def smooth(t, begin, end):
    return ease((t - begin) / (end - begin))


def action(path):
    data = np.load(path)
    a = {"R": {}, "P": {}}
    for key in data.files:
        kind, name = key.split(":", 1)
        if kind in "RP":
            a[kind][name] = data[key]
        elif kind == "a":
            a[name] = data[key].item() if data[key].ndim == 0 else data[key]
    mesh = {k.split(":", 1)[1]: data[k] for k in data.files if k.startswith("mesh:")}
    return a, mesh


def cabin_hooks(a):
    """The study's own table and cup contacts, as scene hooks."""
    t = a["t"]

    def press(world):
        on = ease((world[:, 0] - 0.261) / 0.027) * ease((world[:, 2] + 0.32) / 0.024)
        world[:, 1] += on * np.maximum(0, 0.768 - world[:, 1])

    def touch(side, q):
        if side != "L":
            return
        cup = MUG + smooth(t, 9.33, 10.22) * A([0.041, 0, 0.197])
        radius = np.linalg.norm(q[:, [0, 2]] - cup[[0, 2]], axis=1)
        gap = radius.min() - 0.049
        hold = smooth(t, 9.14, 9.33) - smooth(t, 10.22, 10.36)
        if gap < 0.009:
            q[:, 2] += np.clip(gap, -0.006, 0.006) * hold
        q[:, 1] = np.maximum(q[:, 1], 0.7665)

    a.update(press=press, touch=touch)


class Moved(unittest.TestCase):
    def test_seat_cache(self):
        man = figure.Figure({})
        a, _ = action(next(iter(sorted(REF.glob("*.npz")))))
        a["seat_key"] = 0.457
        for _ in range(2):
            for _ in range(2):
                cached, direct = Mesh(), Mesh()
                man.seated(cached, a)
                man.lower(direct, a)
                self.assertEqual(cached.pack().keys(), direct.pack().keys())
                for key, batch in cached.pack().items():
                    np.testing.assert_array_equal(batch, direct.pack()[key])
            a["P"]["foot.L"] = a["P"]["foot.L"] + [0.02, 0, 0]

    def test_poses(self):
        man = figure.Figure({})
        files = sorted(REF.glob("*.npz"))
        self.assertEqual(len(files), 15)
        worst = 0.0
        for path in files:
            a, want = action(path)
            self.assertEqual(set(a["R"]), set(rig.order))
            if not a["rail"]:
                cabin_hooks(a)
            m = Mesh()
            man.draw(m, a)
            got = m.pack()
            self.assertEqual(list(got), list(want), path.name)
            for name in want:
                self.assertEqual(got[name].shape, want[name].shape, (path.name, name))
                worst = max(worst, float(np.abs(got[name].astype("d") - want[name]).max()))
                self.assertTrue(np.array_equal(got[name], want[name]), (path.name, name, worst))
            self.assertEqual(sum(len(v) for v in got.values()) // 3, 7500)
        print(len(files), "poses identical to the study; largest difference", worst)


if __name__ == "__main__":
    unittest.main()
