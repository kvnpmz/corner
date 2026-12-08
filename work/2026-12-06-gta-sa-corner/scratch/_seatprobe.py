"""scratch/_seatprobe.py - where does the seated hip, knee and crown actually land?

The rig is Y-up; the figure faces +z.  A thigh rotation of +x must swing the knee *forward* (+z);
that fixes the sign.  For a set of Seat/JIS candidate clips this prints, in world metres with the
hip pivot put at pan + 0.03:
  hip, knee (shin head), ankle (foot head), the lowest sole vertex, crown (head-only),
  the torso lean, and the knee's horizontal reach.
usage: python3 scratch/_seatprobe.py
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

SPECS = {
    "carl": dict(name="carl", height=1.82, build="average", skin="dark",
                 shirt="#39434D", trousers="#2C3540", hair="#1E1611", shoe="#241F1A", seed=3),
    "driver": dict(name="driver", height=1.76, build="heavy", skin="dark",
                   shirt="#5A5F63", trousers="#2E3844", hair="#1A1310", shoe="#1F1B17", seed=11),
}


def joints(clip, t=0.0):
    worlds = C.pose_bone_matrices(clip, t)
    names = [b[0] for b in C.BONES]
    out = {}
    PIN = {"spine", "chest", "neck", "head",
           "shoulder.L", "upperarm.L", "forearm.L", "hand.L",
           "shoulder.R", "upperarm.R", "forearm.R", "hand.R"}
    for nm, parent, off in C.BONES:
        i = names.index(nm)
        if parent is None:
            off_v = np.array(off, float)
            W = np.eye(4)
        else:
            pi = names.index(parent)
            off_v = np.array(off, float) - np.array(C.BONES[pi][2], float)
            if parent in PIN:
                # a pinned (counter-rotated) parent: its joint keeps the parent's position
                off_v = np.zeros(3)
            W = out[parent + "_W"].copy()
        L = np.eye(4)
        L[:3, :3] = worlds[i][:3, :3]
        L[:3, 3] = off_v
        out[nm + "_W"] = W @ L
    for nm in ("hips", "spine", "chest", "neck", "head",
               "thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R"):
        out[nm] = out[nm + "_W"][:3, 3].copy()
        out[nm + "_R"] = out[nm + "_W"][:3, :3].copy()
    return out


def pinned_authors(authors):
    """Counter-rotate every upper-body bone so its long axis stays vertical: the hips stay the
    only rotation in the upper body, which is a seater who leans forward from the waist."""
    out = dict(authors)
    for b in ("spine", "chest", "neck", "head"):
        if b not in out:
            out[b] = tuple(-v for v in authors.get("spine", (0, 0, 0)))
    return out


def measure(fig, authors):
    C.CLIPS["SeatProbe"] = {"length": 1.0, "keys": [(0.0, pinned_authors(authors))]}
    fig.assemble()
    V = C.skin(fig, "SeatProbe", 0.0)
    J = joints("SeatProbe")
    hip = J["hips"][1]
    drop = 0.27 - hip
    to_world = lambda p: np.array([p[0], p[1] + drop, p[2]])
    lowest = V[:, 1].min() + drop
    # which rest vertex is lowest, and which bone owns it
    li = int(np.argmin(V[:, 1]))
    owner = np.argmax(fig.W[li])
    own = C.BONES[owner][0]
    hv = fig.head_verts
    crown = V[:hv, 1].max() + drop
    return dict(hip=to_world(J["hips"]), knee=to_world(J["shin.L"]),
                ankle=to_world(J["foot.L"]), lowest=lowest, lowest_bone=own,
                crown=crown, crown_margin=0.72 - crown,
                navel=to_world(J["spine"]), neck=to_world(J["neck"]))


def fmt(m):
    return ("hip y %.3f  knee y %.3f z %+.3f  ankle y %.3f z %+.3f  lowest %.3f (%s) "
            "crown %.3f  margin %+.4f" % (
                m["hip"][1], m["knee"][1], m["knee"][2], m["ankle"][1], m["ankle"][2],
                m["lowest"], m["lowest_bone"], m["crown"], m["crown_margin"]))


CANDIDATES = {
    # A: the Drive clip's numbers (thigh +72, shin -78) with a forward-leaning torso
    "drive+lean": {"hips": (68, 0, 0), "thigh.L": (4, 0, -4), "shin.L": (-70, 0, 0),
                   "thigh.R": (4, 0, 4), "shin.R": (-70, 0, 0)},
    # B: the plan's numbers (thigh +78, shin -72) with a forward-leaning torso
    "plan": {"hips": (78, 0, 0), "thigh.L": (0, 0, -4), "shin.L": (-72, 0, 0),
             "thigh.R": (0, 0, 4), "shin.R": (-72, 0, 0), "head": (-9, 0, 0)},
    # C: a reclined coupe - knees slightly up, shins forward under the dash
    "coupe": {"hips": (62, 0, 0), "thigh.L": (10, 0, -4), "shin.L": (18, 0, 0),
              "thigh.R": (10, 0, 4), "shin.R": (18, 0, 0), "head": (-9, 0, 0)},
    # D: back upright at 18 deg, knees at 90 (thigh 72 more), shins vertical
    "upright18": {"hips": (18, 0, 0), "thigh.L": (72, 0, -4), "shin.L": (72, 0, 0),
                  "thigh.R": (72, 0, 4), "shin.R": (72, 0, 0), "head": (-9, 0, 0)},
}

if __name__ == "__main__":
    for who in ("driver", "carl"):
        fig = Figure(**SPECS[who])
        print("== %s (height %.2f)" % (who, fig.h))
        for nm, auth in CANDIDATES.items():
            print("  %-13s %s" % (nm, fmt(measure(fig, auth))))
