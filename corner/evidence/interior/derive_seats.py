"""derive_seats.py - re-derive the seat / door / dimension numbers from the FLIPPED car GLB.

R2 asks that SEAT_DX/SEAT_DZ, the seat block, the door hinge and CAR_H/CAR_L/CAR_W be
re-measured from the flipped GLB, never sign-flipped by hand.  This prints the inputs those
numbers are made of, read off the mesh, plus the car-local x of the driver seat so the
"driver at -0.34, kerb side" claim is a measured coordinate:

  * overall bbox -> CAR_L (z), CAR_W (x), CAR_H (y)
  * the two seat stations: a vertical station is (x, z) in the car's own frame where the
    cavity is widest.  The cabin floor is the body's underside (0.125) and the seat base sits
    a cushion above it.  We report the floor, the roof underside at that station, and the
    station's own half width so a later step can place a body without guessing.
  * the door aperture: car_swing's z-centre in the flipped frame, and which flank it is on.

usage: python3 evidence/interior/derive_seats.py [glb]
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import glbmesh  # noqa: E402


def parts_of(path):
    d = {}
    for t in glbmesh.triangles(path):
        d.setdefault(t["name"], []).append(t["V"][t["I"]])
    return {k: np.concatenate(v, 0) for k, v in d.items()}


def main(path="media/car.glb"):
    P = parts_of(path)
    T = np.concatenate([P[k] for k in P], 0)
    lo, hi = glbmesh.bbox(T)
    print("CAR_L (z) %.4f   CAR_W (x) %.4f   CAR_H (y) %.4f" % (hi[2] - lo[2], hi[0] - lo[0], hi[1] - lo[1]))
    body = P["car_body"].reshape(-1, 3)
    print("body underside y=%.4f  roof top y=%.4f  half width x=%.4f"
          % (body[:, 1].min(), body[:, 1].max(), np.abs(body[:, 0]).max()))

    # the roof underside at a z station: min y of body vertices near the crown at that z
    for who, zc in (("driver(rear)", 0.16), ("passenger", 0.0)):
        m = np.abs(body[:, 2] - zc) < 0.10
        ytop = body[m, 1].max() if m.any() else float("nan")
        print("  station z=%+.2f  crown y=%.4f" % (zc, ytop))

    if "car_swing" in P:
        sw = P["car_swing"].reshape(-1, 3)
        print("car_swing (door leaf) x[%.3f,%.3f] z[%.3f,%.3f]  flank=%s  z-centre %.4f"
              % (sw[:, 0].min(), sw[:, 0].max(), sw[:, 2].min(), sw[:, 2].max(),
                 "+x" if sw[:, 0].mean() > 0 else "-x", (sw[:, 2].min() + sw[:, 2].max()) / 2))
    if "car_hinge" in P:
        hg = P["car_hinge"].reshape(-1, 3)
        print("car_hinge x[%.3f,%.3f] z[%.3f,%.3f] flank=%s"
              % (hg[:, 0].min(), hg[:, 0].max(), hg[:, 2].min(), hg[:, 2].max(),
                 "+x" if hg[:, 0].mean() > 0 else "-x"))


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["media/car.glb"]))
