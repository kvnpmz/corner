"""apertures.py - R4's triangle zones, re-derived on the FLIPPED car_body.

PLAN-interior.md R4 measured these bounds BEFORE the flip (nose at +z): windscreen
(z 0.30-0.80, y>1.05), side L (x>0.60), side R (x<-0.60), backlight (z -0.90..-0.50), roof kept
(z -0.50..0.10, y>1.43).  After the flip z -> -z, so every z bound flips sign; x is unchanged
for a count (the body is x-symmetric).  This prints the counts on both frames from the built GLB
so the cut can be placed on measurements of the frame the car is actually in.

usage: python3 evidence/interior/apertures.py [glb]
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import glbmesh  # noqa: E402


def body(path):
    for t in glbmesh.triangles(path):
        if t["name"] == "car_body":
            return t["V"][t["I"]]
    raise SystemExit("no car_body in %s" % path)


def count(T, mask):
    # a triangle belongs to a zone if its centroid is in the zone (centroid is the stable,
    # flip-invariant attribution; a corner test over-counts on the seam rings)
    c = T.mean(axis=1)
    return int(mask(c[:, 0], c[:, 1], c[:, 2]).sum())


def main(path="media/car.glb"):
    T = body(path)
    n = len(T)
    print("car_body tris: %d" % n)
    # FLIPPED frame: nose at -z.  windscreen/front glass is at z<0, backlight at z>0.
    zones_flip = {
        "windscreen": lambda x, y, z: (z > -0.80) & (z < -0.30) & (y > 1.05),
        "backlight":  lambda x, y, z: (z > 0.50) & (z < 0.90),
        "sideL":      lambda x, y, z: (x > 0.60),
        "sideR":      lambda x, y, z: (x < -0.60),
        "roof_keep":  lambda x, y, z: (z > -0.10) & (z < 0.50) & (y > 1.43),
    }
    print("\n-- FLIPPED frame (nose -z) --")
    tot = 0
    for k, m in zones_flip.items():
        c = count(T, m)
        print("  %-11s %6d" % (k, c))
        if k != "roof_keep":
            tot += c
    print("  cut total %d (%.1f%% of body)" % (tot, 100.0 * tot / n))

    # body extents, so the void/cutters can be sized on them
    P = T.reshape(-1, 3)
    print("\nbody extents x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]"
          % (P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(),
             P[:, 2].min(), P[:, 2].max()))


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["media/car.glb"]))
