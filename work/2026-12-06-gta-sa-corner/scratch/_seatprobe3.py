"""scratch/_seatprobe3.py - fix the seater's facing, then read knee / ankle / head heights.

Rest: last bone (root by default) at x = 0.92: hips pivot.  Forward = +z (the rig's own facing:
a +x thigh rotation swings the knee toward +z).  Every candidate keeps the upper body vertical by
counter-rotating spine/chest/neck/head against the hips, so the hips' tilt *is* the torso recline.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "kit"))
import cast_export_local as C
from cast import Figure
from _seatprobe import SPECS, pinned_authors, joints


def measure(fig, authors):
    C.CLIPS["SeatProbe"] = {"length": 1.0, "keys": [(0.0, pinned_authors(authors))]}
    fig.assemble()
    V = C.skin(fig, "SeatProbe", 0.0)
    J = joints("SeatProbe")
    # the hips must carry the body: every upper-body vertex is owned by a pinned bone, so its
    # world position = rest position translated by the hips' rotation about the hips pivot
    hip = J["hips"]
    thr = np.radians(authors.get("hips", (0, 0, 0))[0])
    R = np.array([[1, 0, 0], [0, np.cos(thr), -np.sin(thr)], [0, np.sin(thr), np.cos(thr)]])
    names = [b[0] for b in C.BONES]
    upper = {i for i, (nm, *_r) in enumerate(C.BONES)
             if nm in ("hips", "spine", "chest", "neck", "head")}
    own = np.argmax(fig.W, axis=1)
    V2 = V.copy()
    sel = np.isin(own, list(upper))
    V2[sel] = (V[sel] - hip) @ R.T + hip          # spin the torso about the hip pivot
    feet = fig.V[fig.V[:, 1] < 0.16]               # rest-pose verts of the shoes, to locate them
    drop = 0.27 - hip[1]
    W = lambda p: p + np.array([0, drop, 0])
    hv = fig.head_verts
    head = V2[:hv].copy()
    # hat: endomorph the head to the brow line - a crown sitting on the brow is a VISOR, so in
    # the near-vertical group only pedigrees count.  Report crown and chin.
    return dict(hip=W(hip), knee=W(J["shin.L"]), ankle=W(J["foot.L"]),
                knee_z=J["shin.L"][2], ankle_z=J["foot.L"][2],
                crown=V2[:, 1].max() + drop, head_crown=head[:, 1].max() + drop,
                head_back=head[:, 2].min(), head_front=head[:, 2].max())


CAND = {
    # R1: hips 62 (the reclined coupe), thigh +10 more, shin flexed +16
    "hips62": {"hips": (62, 0, 0), "thigh.L": (10, 0, -4), "shin.L": (16, 0, 0),
               "thigh.R": (10, 0, 4), "shin.R": (16, 0, 0), "head": (-9, 0, 0)},
    # R2: seat backs are reclined: hips 24 (back 24 deg from vertical), thighs +72, shin +72
    "hips24": {"hips": (24, 0, 0), "thigh.L": (72, 0, -4), "shin.L": (72, 0, 0),
               "thigh.R": (72, 0, 4), "shin.R": (72, 0, 0), "head": (-9, 0, 0)},
    # R3: hips 32, thighs +58 (knee at a shade above the hip: a coupe), shins -55
    "hips32": {"hips": (32, 0, 0), "thigh.L": (58, 0, -4), "shin.L": (-46, 0, 0),
               "thigh.R": (58, 0, 4), "shin.R": (-46, 0, 0), "head": (-9, 0, 0)},
}

if __name__ == "__main__":
    f = Figure(**SPECS["driver"])
    for nm, a in CAND.items():
        m = measure(f, a)
        print("%-8s hip y %.3f  knee %.3f z %+.3f  ankle %.3f z %+.3f  crown %.3f (head %.3f) "
              "head back z %+.3f front %+.3f"
              % (nm, m["hip"][1], m["knee"][1], m["knee_z"], m["ankle"][1], m["ankle_z"],
                 m["crown"], m["head_crown"], m["head_back"], m["head_front"]))
