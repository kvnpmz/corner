"""scratch/_parity.py - is the posed seat DEPENDENT on the pose after all?

Render (or at least numerically reproduce) the baked seat: the glb's vertices vs the in-memory
exporter path at the same pose.  If the glb shows a seat (crown ~1.33 at hips 0.44) and the
in-memory path shows a crouch (crown 1.33 with the figure lifted 0.65), they disagree and one of
them is wrong.  This prints, for each clip pose: hips joint y (FK), crown (FK), crown (skinned),
crown (skinned after C.fk's own lower), and the mesh's lowest vertex.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))

import animate as A          # noqa: E402
import cast_export as CE     # noqa: E402
import cast_rig as R         # noqa: E402
from cast import Figure      # noqa: E402

SPECS = {"carl": dict(name="carl", height=1.82, build="average", skin="dark",
                      shirt="#39434D", trousers="#2C3540", hair="#1E1611", shoe="#241F1A", seed=3)}


def fk_crown(fig, W):
    """crown by applying the matrices to REST vertices (a glTF player's own skin), not the
    exporter's skinned ones - the second opinion."""
    rest = [np.eye(4) for _ in R.BONES]
    for i, (nm, parent, p) in enumerate(R.BONES):
        rest[i][:3, 3] = np.array(p, float)
    out = fig.V.copy()
    best = np.argmax(fig.W, axis=1)
    for b in range(len(R.BONES)):
        sel = best == b
        if not sel.any():
            continue
        S = W[b] @ np.linalg.inv(rest[b])
        out[sel] = fig.V[sel] @ S[:3, :3].T + S[:3, 3]
    return out


if __name__ == "__main__":
    fig = Figure(**SPECS["carl"])
    fig.assemble()
    hv = fig.head_verts
    sit = A.sit_key(0.0, 0.0, 0.0)
    print("sit_key hips key:", sit["hips"], " footL:", sit.get("footL"), " footR:", sit.get("footR"))
    for nm, W in (("raw fk(sit)", R.fk(sit)), ("seated_world(sit)", A.seated_world(sit))):
        V = fk_crown(fig, W)
        print("  %-20s hips y %.3f  crown %.3f  lowest %.3f" % (
            nm, W[R.NAMES.index("hips")][1, 3], V[:hv, 1].max(), V[:, 1].min()))
    # what bones does sit_key return?
    print("  sit bones: " + ", ".join("%s=%s" % (k, tuple(round(x, 1) for x in v))
                                     for k, v in sit.items() if isinstance(v, tuple)))
