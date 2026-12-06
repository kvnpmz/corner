"""unproject.py - screen pixel -> world point on the road plane (y = 0) for a shot.

Used to name the exact world coordinate of a sampled region so the albedo solve and the
pixel measurement refer to the same place.

usage: python3 evidence/unproject.py SHOT SX SY [HEIGHT]
"""
import sys
import numpy as np

sys.path.insert(0, "evidence")
from project_sample import SHOTS, basis  # noqa: E402


def unproject(shot, sx, sy, plane_y=0.0):
    cam, f, r, u, fl = basis(shot)
    d = f * fl + r * (sx - shot["w"] * 0.5) + u * (-(sy - shot["h"] * 0.5))
    t = (plane_y - cam[1]) / d[1]
    return cam + d * t, t


if __name__ == "__main__":
    shot = SHOTS[int(sys.argv[1])]
    sx, sy = float(sys.argv[2]), float(sys.argv[3])
    y = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
    p, t = unproject(shot, sx, sy, y)
    print(f"screen ({sx:.0f},{sy:.0f}) on plane y={y}: world "
          f"x {p[0]:.3f}  y {p[1]:.3f}  z {p[2]:.3f}   (ray length {t:.2f} m)")
