"""scratch/_seated_margin.py - the crown margin of the LIVE seated pose (kit/animate.py), as the
exporter will bake it: kit/cast_export.py's clip -> posed skin -> world, reported against the
coupe roof underside (0.72) and the seat pan (0.24).

It runs the geometry through the same path the exporter does (cast_export.posed_matrices if it
exists, else animate.seated_world), then applies that path's skinning to the figure's vertices.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))

import animate as A          # noqa: E402
import cast_rig as R         # noqa: E402
from cast import BONES, Figure  # noqa: E402

SPECS = {
    "carl": dict(name="carl", height=1.82, build="average", skin="dark",
                 shirt="#39434D", trousers="#2C3540", hair="#1E1611", shoe="#241F1A", seed=3),
    "driver": dict(name="driver", height=1.76, build="heavy", skin="dark",
                   shirt="#5A5F63", trousers="#2E3844", hair="#1A1310", shoe="#1F1B17", seed=11),
}
PAN = 0.24
ROOF = 0.72


def skin_world(fig, W):
    """rigid skin with world matrices W (per bone, rig order), as cast_export/skin does."""
    rest = [np.eye(4) for _ in BONES]
    for i, (nm, parent, p) in enumerate(BONES):
        rest[i][:3, 3] = np.array(p, float)
    out = fig.V.copy()
    best = np.argmax(fig.W, axis=1)
    for b in range(len(BONES)):
        sel = best == b
        if not sel.any():
            continue
        S = W[b] @ np.linalg.inv(rest[b])
        out[sel] = fig.V[sel] @ S[:3, :3].T + S[:3, 3]
    return out


def report(who):
    fig = Figure(**SPECS[who])
    fig.assemble()
    W = A.seated_world(A.drive_key(1.0))
    V = skin_world(fig, W)
    hi = R.NAMES.index("hips")
    hip = W[hi][:3, 3].copy()
    hv = fig.head_verts
    head = V[:hv]
    crown = head[:, 1].max()
    head_y = np.percentile(head[:, 1], [0, 50, 100])
    tv = np.isfinite(V).all()
    print("  %-6s hips %.3f  head y %.3f..%.3f (median %.3f)  crown %.3f  margin %+.4f  "
          "pan->crown %.3f  knee fwd %+.3f y %.3f  head z %+.3f..%+.3f"
          % (who, hip[1], head_y[0], head_y[2], head_y[1], crown, ROOF - crown, crown - PAN,
             R.fwd(R.knee(W, "L")), R.knee(W, "L")[1], head[:, 2].min(), head[:, 2].max()))
    return crown, hip[1]


if __name__ == "__main__":
    print("live seated pose (animate.sit_key via drive_key) against roof %.2f / pan %.2f"
          % (ROOF, PAN))
    for w in ("carl", "driver"):
        report(w)
