"""Reference side of the figure check: the Afterrain V4 study poses and draws its own man.

    /workspace/venv/bin/python3 -B part15/figure_reference.py

Keeps, for a spread of ferry and cabin frames, the study's action (bone rotations, heads,
anchors and face channels) and the triangles `actor.draw` made from it, so that
`part15/test_figure.py` can feed the same action to the moved code and compare.  Reads the
study, writes only `out/part15/tmp/figure`.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V4 = Path("/workspace/test/afterrain/v4")
sys.path.insert(0, str(V4 / "src"))
import numpy as np  # noqa: E402

import actor  # noqa: E402
from model import Mesh  # noqa: E402

FRAMES = {False: (0, 37, 98, 179), True: (9, 52, 109, 154, 204, 218, 235, 248, 280, 306, 374)}
out = ROOT / "out/part15/tmp/figure"
out.mkdir(parents=True, exist_ok=True)
assert Path(actor.__file__).resolve().parent == V4 / "src"
count = 0
for studio, frames in FRAMES.items():
    for f in frames:
        m = Mesh()
        a = actor.draw(m, f / 30, studio)
        flat = {}
        for k, v in a.items():
            if k in ("R", "P"):
                flat.update({f"{k}:{bone}": value for bone, value in v.items()})
            else:
                flat["a:" + k] = np.asarray(v)
        pack = m.pack()
        np.savez(out / f"{'cabin' if studio else 'ferry'}-{f:03d}.npz", **flat, **{"mesh:" + k: v for k, v in pack.items()})
        count += 1
        assert sum(len(v) for v in pack.values()) // 3 == 7500
print("RESULT figure reference", count, "poses")
