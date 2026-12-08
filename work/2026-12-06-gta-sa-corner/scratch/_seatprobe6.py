"""scratch/_seatprobe6.py - seated pose A, measured per owned bone (exporter weights), Y-up, +z forward.

Facts pinned:
  * forward = +z (thigh +45 -> the foot goes to z -0.635, so a POSITIVE thigh swings the foot BACK;
    a seated man's knee and foot are FORWARD of the hip -> NEGATIVE thigh, POSITIVE shin for the foot);
  * the trunk joints are dx=dy=0 in this rig, so their world translations compose: a `spine` swing
    of -s moves the chest/head forward by sin(s) * 0.16 m and down by (1-cos s) * 0.16;
  * a `chest` pitch moves the head about the chest joint: sin(c) * 0.22 forward.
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
from _seatprobe5 import owner_stats

PAN = 0.24
HIP = 0.27
ROOF = 0.72


def seat_strip(fig, a, hip_z=HIP):
    V, s = owner_stats(fig, a)
    hip_rest = float(C.BONES[[b[0] for b in C.BONES].index("hips")][2][1])
    dz = hip_z - hip_rest
    W = lambda p: np.array([p[0], p[1] + dz, p[2]])
    out = dict(dz=dz)
    for nm in ("head", "spine", "chest", "thigh.L", "shin.L"):
        if nm in s:
            out[nm] = (W(s[nm]["lo"]), W(s[nm]["hi"]))
    # the crown = the top of the head bone's own vertices
    out["crown"] = out["head"][1][1]
    return out


CAND = {
    # torso: spine -20 forward, chest +6 (a little chin-tuck back), head -9 (chin over chest)
    # legs : thigh -72 (knee up and forward), shin +72 (foot back under the knee), feet flat
    "seatA": {"spine": (-20, 0, 0), "chest": (6, 0, 0), "head": (-9, 0, 0),
              "thigh.L": (-66, 0, -4), "shin.L": (62, 0, 0),
              "thigh.R": (-66, 0, 4), "shin.R": (62, 0, 0),
              "foot.L": (-20, 0, 0), "foot.R": (-20, 0, 0)},
    # knee lower than the hip (coupe): thigh -50, shin +90
    "seatB": {"spine": (-18, 0, 0), "chest": (4, 0, 0), "head": (-9, 0, 0),
              "thigh.L": (-50, 0, -4), "shin.L": (84, 0, 0),
              "thigh.R": (-50, 0, 4), "shin.R": (84, 0, 0),
              "foot.L": (-30, 0, 0), "foot.R": (-30, 0, 0)},
    # the plan's numbers, signs as the pictures require: thigh 78 forward, shin 72
    "seatC": {"spine": (-20, 0, 0), "chest": (6, 0, 0), "head": (-9, 0, 0),
              "thigh.L": (-78, 0, -4), "shin.L": (72, 0, 0),
              "thigh.R": (-78, 0, 4), "shin.R": (72, 0, 0),
              "foot.L": (-20, 0, 0), "foot.R": (-20, 0, 0)},
}

if __name__ == "__main__":
    for who in ("driver", "carl"):
        f = Figure(**SPECS[who])
        print("== %s h %.2f" % (who, f.h))
        for nm, a in CAND.items():
            r = seat_strip(f, a)
            knee = r.get("thigh.L")
            foot = r.get("shin.L")
            hd = r["head"]
            print("  %-6s crown %.3f margin %+.4f | head y %.3f..%.3f z %+.3f..%+.3f | "
                  "knee y %.3f..%.3f z %+.3f | foot y %.3f..%.3f z %+.3f..%+.3f"
                  % (nm, r["crown"], ROOF - r["crown"], hd[0][1], hd[1][1],
                     hd[0][2], hd[1][2], knee[0][1], knee[1][1], knee[1][2],
                     foot[0][1], foot[1][1], foot[0][2], foot[1][2]))
