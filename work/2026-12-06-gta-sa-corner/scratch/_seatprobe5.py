"""scratch/_seatprobe5.py - the seated pose, with the exporter's real weights.

_seatprobe4 placed joints with the exporter's chain arithmetic and got `spine` to 0.787 at a 0.27
hip, which is impossible (rest spine = hip + 0.16); so that arithmetic is not what the skinning
does.  This probe uses the thing that matters: for every vertex, the bone that OWNS it
(argmax of fig.W, as scratch/cast_export_local.skin() does) and where the box's own -y
(base->head) vector points after the world rotation.  Nothing is assumed about which axis `rot()`
turns.

Forward direction is decided once and reported: for a candidate with a 45 deg thigh swing, the
rest thigh's -y maps to either +z (forward) or -z.  The figure faces +z.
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


def owner_stats(fig, authors):
    C.CLIPS["SeatProbe"] = {"length": 1.0, "keys": [(0.0, authors)]}
    fig.assemble()
    V = C.skin(fig, "SeatProbe", 0.0)
    names = [b[0] for b in C.BONES]
    own = np.argmax(fig.W, axis=1)
    stats = {}
    for i, (nm, parent, off) in enumerate(C.BONES):
        sel = own == i
        if not sel.any():
            continue
        rest = fig.V[sel]
        pos = V[sel]
        stats[nm] = dict(
            rest_lo=rest.min(0), rest_hi=rest.max(0),
            lo=pos.min(0), hi=pos.max(0), cen=pos.mean(0),
            up=(pos[:, 1].max() - pos[:, 1].min()),
        )
    return V, stats


def report(fig, nm, a):
    V, s = owner_stats(fig, a)
    head = s.get("head") or s.get("neck") or {}
    print("   %-10s spine %s  knee %s  anklefoot %s  head %s" % (
        nm,
        ("y %.3f z %+.3f" % (s["spine"]["cen"][1], s["spine"]["cen"][2])) if "spine" in s else "-",
        ("c y %.3f z %+.3f | hip y %.3f" % (s["thigh.L"]["cen"][1], s["thigh.L"]["cen"][2],
                                            s["shin.L"]["lo"][1])) if "thigh.L" in s and "shin.L" in s else "-",
        ("y %.3f z %+.3f" % (s["foot.L"]["cen"][1], s["foot.L"]["cen"][2]))
        if "foot.L" in s else "-",
        ("y %.3f z %+.3f" % (head["cen"][1], head["cen"][2])) if head else "-"))
    return V, s


if __name__ == "__main__":
    f = Figure(**SPECS["driver"])
    f.assemble()
    hv = f.head_verts
    print("rest: head verts %d  head crown %.3f" % (hv, f.V[:hv, 1].max()))
    print("rest spine verts owner distribution (first 4000):")
    own = np.argmax(f.W, axis=1)
    for i, (nm, *_r) in enumerate(C.BONES):
        n = int((own == i).sum())
        if n:
            print("   %-11s %5d  rest y %.3f..%.3f" % (nm, n, f.V[own == i, 1].min(),
                                                       f.V[own == i, 1].max()))
    CAND = {
        "thigh+45": {"thigh.L": (45, 0, 0), "thigh.R": (45, 0, 0)},
        "spineF14": {"spine": (14, 0, 0), "chest": (-14, 0, 0), "head": (-9, 0, 0)},
        "spineB10": {"spine": (-10, 0, 0), "chest": (10, 0, 0), "head": (-9, 0, 0)},
    }
    for nm, a in CAND.items():
        report(f, nm, a)
