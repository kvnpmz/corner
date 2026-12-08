"""Which way does the built head actually face?  Run: python3 scratch/face180.py

The head is a loft of ROWS x THETAS; the FACE is the column theta = pi (x = 0, z = -1), the back
the column theta = 0.  `sculpt` puts the nose on whichever side it extends.  The shoes are
authored toe -z, so the feet are the reference: a head that faces the same way the toes point is
the body's forward.  This prints, for the driver:
  - the head's own ridge (theta = pi) before and after sculpt, at the nose row
  - the head's centroid z, the yaw of the ear pair (ears sit back of the midline)
  - the toe-most shoe vertex

Before the fix: the sculpt added at +z (z +0.454 against -0.409 on the same row) and the ear pair
sat +z of the head's depth - a nose on the back of the skull.  After: the ridge is -z and the
ears are +z, the shoe toe is still -z, so face and feet agree.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
from cast import Figure, THETAS, prof, ring_pt  # noqa: E402

HW = {k: 1.0 for k in ("brow", "socket", "cheek", "hollow", "nose", "lip", "chin", "jaw")}


def main():
    fig = Figure(name="driver", height=1.76, build="heavy", skin="dark",
                 shirt="#5A5F63", trousers="#2E3844", hair="#1A1310", shoe="#1F1B17", seed=11)
    nc = len(THETAS)
    nose_row = int(np.argmin(abs(np.array([r[0] for r in __import__("cast").ROWS]) - 0.59)))
    row = fig.parts[0][0][nose_row * nc:(nose_row + 1) * nc]
    hw, zf, zb = prof(__import__("cast").ROWS[nose_row][0])
    x_ridge, z_ridge = ring_pt(math.pi, __import__("cast").ROWS[nose_row][0], hw, zf, zb, HW)
    x_back, z_back = ring_pt(0.0, __import__("cast").ROWS[nose_row][0], hw, zf, zb, HW)
    head = fig.parts[0][0]
    ear = fig.parts[1][0].mean(0)
    shoes = np.vstack([p[0] for p in fig.parts if p[3] == "shoe"])
    print("nose row theta=pi  z %+.3f (sculpted ridge)   theta=0 z %+.3f (back of skull)"
          % (z_ridge * fig.head_height, z_back * fig.head_height))
    print("head row z range   %+.3f..%+.3f   centroid z %+.3f"
          % (row[:, 2].min(), row[:, 2].max(), head.mean(0)[2]))
    print("ear centroid       x %+.3f y %+.3f z %+.3f (ears sit BACK of the midline)"
          % tuple(ear))
    print("shoe toe-most z    %+.3f" % shoes[:, 2].min())
    # the ear's z alone is a weak tell (it is only 12 mm behind the midline); the face is the
    # NOSE, and the nose is the surface vertex on the head's own ridge line, x = 0, at eye level
    ey = fig.chin + (fig.crown - fig.chin) * (1.0 - 0.55)
    ridge = head[(np.abs(head[:, 0]) < 0.004) & (np.abs(head[:, 1] - ey) < 0.01)]
    nose_z = float(ridge[:, 2].min()) if len(ridge) else float("nan")
    print("nose (x 0, eye level) z %+.3f  vs back of skull z %+.3f" % (nose_z, ridge[:, 2].max()))
    face_back = nose_z < -0.03 and ridge[:, 2].max() > 0.03 and ear[2] > 0.0
    feet_back = shoes[:, 2].min() < 0.0
    print("face on -z: %s   feet on -z: %s   agree: %s"
          % (face_back, feet_back, face_back == feet_back))
    return 0 if (face_back == feet_back) else 1


if __name__ == "__main__":
    raise SystemExit(main())
