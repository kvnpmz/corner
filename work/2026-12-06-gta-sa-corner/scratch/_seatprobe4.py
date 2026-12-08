"""scratch/_seatprobe4.py - the seated pose with the hips bone named for what it is.

Viewer facts pinned from _seatprobe3 (forward = +z):
  * a THIGH x-rotation of +a carries the knee to z = -sin(a)*L_thigh: +a swings the knee BACKWARD;
    the knee goes forward with a NEGATIVE thigh angle (so the Drive clip's +72 tucked the knees
    under the seat, which no picture of a seated man shows);
  * a SHIN x-rotation of -b carries the ankle forward by sin(b)*L_shin;
  * the hips' tilt (with spine/chest/neck/head counter-rotated) is a rest-pose effect only: the
    spine is exactly vertical in rest, so a "hips" x-rotation moves nobody.  For a torso that
    really leans, the pose rotates `spine` and pins chest/neck/head against it.

So the seat is authored as: spine lean (torso), thigh negative (knee forward), shin (foot down).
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
from _seatprobe import SPECS

PIN = {"chest", "neck", "head"}


def measure(fig, authors):
    C.CLIPS["SeatProbe"] = {"length": 1.0, "keys": [(0.0, authors)]}
    fig.assemble()
    V = C.skin(fig, "SeatProbe", 0.0)
    names = [b[0] for b in C.BONES]
    hi = names.index("hips")
    hip_rest = np.array(C.BONES[hi][2], float)        # (0, 0.92, 0)
    drop = 0.27 - hip_rest[1]
    # the rig's own facing: thigh rest offset (0,-0.43,0); test both signs of a 45 deg thigh
    # swing and take the one where the sole lands FORWARD of the hips (z > hip z).
    return dict(hip=hip_rest + np.array([0, drop, 0]), V=V + np.array([0, drop, 0]), fig=fig)


def knee_seat(fig, authors):
    m = measure(fig, authors)
    V = m["V"]
    up = 1
    # the knee: the joint of shin.L under the exporter's own skinning
    worlds = C.pose_bone_matrices("SeatProbe", 0.0)
    names = [b[0] for b in C.BONES]
    # accumulate translations down the chain, honouring the pins (a pinned child keeps the
    # parent's joint position)
    acc = {}
    for nm, parent, off in C.BONES:
        i = names.index(nm)
        if parent is None:
            p = np.array(off, float)
        else:
            o = np.array(off, float) - np.array(C.BONES[names.index(parent)][2], float)
            if parent in PIN:
                o = np.zeros(3)
            p = acc[parent] + worlds[names.index(parent)][:3, :3] @ o
        acc[nm] = p
    return m, acc


CAND = {
    # spine 14 back-layering, knee forward 72 (thigh -72), shin +72 (foot back under the knee)
    "seatA": {"spine": (14, 0, 0), "chest": (-14, 0, 0), "neck": (0, 0, 0), "head": (-9, 0, 0),
              "thigh.L": (-72, 0, -4), "shin.L": (72, 0, 0),
              "thigh.R": (-72, 0, 4), "shin.R": (72, 0, 0)},
    # the same with the foot a little forward (shin 60) -> ankle under the knee
    "seat60": {"spine": (14, 0, 0), "chest": (-14, 0, 0), "head": (-9, 0, 0),
               "thigh.L": (-72, 0, -4), "shin.L": (60, 0, 0),
               "thigh.R": (-72, 0, 4), "shin.R": (60, 0, 0)},
    # knees lower than the hip (coupe), foot tucked back: thigh -58, shin 100
    "seatB": {"spine": (14, 0, 0), "chest": (-14, 0, 0), "head": (-9, 0, 0),
              "thigh.L": (-58, 0, -4), "shin.L": (100, 0, 0),
              "thigh.R": (-58, 0, 4), "shin.R": (100, 0, 0)},
}

if __name__ == "__main__":
    f = Figure(**SPECS["driver"])
    print("h = %.3f" % f.h)
    for nm, a in CAND.items():
        m, acc = knee_seat(f, a)
        V = m["V"]
        hv = f.head_verts
        low = V[:, 1].min()
        li = int(np.argmin(V[:, 1]))
        own = C.BONES[int(np.argmax(f.W[li]))][0]
        print("%-7s knee y %.3f z %+.3f  ankle y %.3f z %+.3f  lowest %.3f (%s)  "
              "crown %.3f  foot z %+.3f"
              % (nm, acc["shin.L"][1], acc["shin.L"][2] - 0, acc["foot.L"][1],
                 acc["foot.L"][2], low, own, V[:, 1].max(),
                 V[:, 2][np.argmin(V[:, 1])]))
