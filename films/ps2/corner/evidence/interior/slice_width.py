"""slice_width.py - half-width of car_body at z stations, and where each landmark part sits.

Answers one question with numbers: which end of the built car_body is the NOSE?  The loft's last
section (y450) is the widest (u 0.80); its first (y000) is the narrowest (u 0.58).  So the narrow
end is the nose, and a slice of max|x| against z says which end that is in the GLB.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import glbmesh  # noqa: E402


def main(path="media/car.glb"):
    parts = {}
    for t in glbmesh.triangles(path):
        parts.setdefault(t["name"], []).append(t["V"][t["I"]])
    parts = {k: np.concatenate(v, 0) for k, v in parts.items()}
    body = parts["car_body"].reshape(-1, 3)
    print("car_body slices (max|x| of vertices within +-0.05 of z):")
    for z in np.arange(-2.2, 2.21, 0.2):
        m = np.abs(body[:, 2] - z) < 0.05
        if m.any():
            print("  z %+5.2f  halfwidth %.3f  ytop %.3f" % (z, np.abs(body[m, 0]).max(), body[m, 1].max()))
    print("\nlandmark parts, z-range:")
    for k in ("car_bumper_nose", "car_bumper_tail", "car_grille", "car_grille_1",
              "car_taillights", "car_wing", "car_deck_seam", "car_roof", "car_glass"):
        if k in parts:
            v = parts[k].reshape(-1, 3)
            print("  %-18s z[%+.3f,%+.3f]  y[%.3f,%.3f]" % (k, v[:, 2].min(), v[:, 2].max(),
                                                            v[:, 1].min(), v[:, 1].max()))


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["media/car.glb"]))
