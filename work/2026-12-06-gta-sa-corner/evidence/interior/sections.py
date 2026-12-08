"""sections.py - horizontal + vertical cross-sections of car_body, to size the cabin cavity.

Prints, for z stations along the car, the body's x-extent and y-extent inside a thin slab, so a
cavity solid can be built to fit INSIDE the shell with a wall left on each side.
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
            return t["V"][t["I"]].reshape(-1, 3)
    raise SystemExit("no body")


def main(path="media/car.glb"):
    P = body(path)
    print("z-station  xmin  xmax  |x|max  ymin_of_top  ymax  nverts")
    for z in np.arange(-2.2, 2.21, 0.2):
        m = np.abs(P[:, 2] - z) < 0.06
        if not m.any():
            print("  z %+5.2f  (no verts)" % z)
            continue
        q = P[m]
        print("  z %+5.2f  %6.3f %6.3f  %6.3f   %6.3f %6.3f  %d"
              % (z, q[:, 0].min(), q[:, 0].max(), np.abs(q[:, 0]).max(),
                 np.percentile(q[:, 1], 5), q[:, 1].max(), len(q)))
    # the greenhouse: at half-width x, the y of the top surface at a few z
    print("\ncrown y at x in [-0.3,0.3] by z:")
    for z in np.arange(-1.0, 1.01, 0.2):
        m = (np.abs(P[:, 2] - z) < 0.08) & (np.abs(P[:, 0]) < 0.30)
        if m.any():
            print("  z %+5.2f  top y %.3f  bottom y %.3f" % (z, P[m, 1].max(), P[m, 1].min()))


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["media/car.glb"]))
