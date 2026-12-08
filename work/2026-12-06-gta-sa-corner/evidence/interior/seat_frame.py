"""seat_frame.py - where the two men actually land, in world metres and in the car's own frame.

The film maps a car-local GLB point p to world  W(p) = car_centre + R_y(yaw) p, with the car's
yaw read from blocking.json (pi in every shot).  For yaw = pi, R_y(pi) p = (-x, y, -z), so
    world_x = car_x - glb_x      world_z = car_z - glb_z.
This script prints, for the driver (edit.tsx: position = car + SEAT_DRIVER, a WORLD offset) and
for the walker/passenger (blocking.py: man[].pos), the world point and the car-local GLB point it
corresponds to, so "kerb side" is a number and not a sentence.  Kerb = the pavement the walker
came from, world x < car_x (street.py pavement sits at |x| 4.8..7.0 on the +y-negative side).

usage: python3 evidence/interior/seat_frame.py [frame]
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

CAR_HALF_W = 0.95     # car_body's own half width (measured on the GLB, slice_width.py)
ROOF_TOP = 1.54       # overall bbox height, same GLB


def main(f=None):
    d = json.load(open(os.path.join(ROOT, "blocking.json")))
    f = int(f) if f is not None else 900
    c = d["car"][f]
    yaw = c[3]
    man = d["man"][f]
    seatd = d["car_box"]["seat"]["driver"]
    print("frame %d  car world (x=%.3f y=%.3f z=%.3f)  yaw=%.4f" % (f, c[0], c[1], c[2], yaw))
    print("  kerb is world x < car_x=%.3f  (pavement);  half width %.2f, roof top %.2f"
          % (c[0], CAR_HALF_W, ROOF_TOP))

    def raea_inv(p):
        # world -> car-local GLB:  glb = R_y(-yaw) (p - centre)
        dx, dz = p[0] - c[0], p[2] - c[2]
        ca, sa = math.cos(-yaw), math.sin(-yaw)
        # R_y(theta): x' = x cos + z sin ; z' = -x sin + z cos
        gx = dx * ca + dz * sa
        gz = -dx * sa + dz * ca
        return gx, gz

    # driver: edit.tsx adds SEAT_DRIVER in WORLD
    dw = (c[0] + seatd["x"], 0.0, c[2] + seatd["z"])
    gx, gz = raea_inv(dw)
    print("  DRIVER  world x=%.3f z=%.3f  -> car-local glb x=%+.3f z=%+.3f  %s"
          % (dw[0], dw[2], gx, gz,
             "KERB" if dw[0] < c[0] else "ROAD", ))
    print("          |glb x|=%.3f vs half width %.2f -> %s the paint"
          % (abs(gx), CAR_HALF_W, "inside" if abs(gx) < CAR_HALF_W else "OUTSIDE"))

    # passenger / walker: man[].pos already world
    m = man["pos"]
    gx, gz = raea_inv((m[0], m[1], m[2]))
    print("  WALKER  world x=%.3f z=%.3f (pose %s) -> car-local glb x=%+.3f z=%+.3f  %s"
          % (m[0], m[2], man.get("pose"), gx, gz,
             "KERB" if m[0] < c[0] else "ROAD"))
    print("          |glb x|=%.3f vs half width %.2f -> %s the paint"
          % (abs(gx), CAR_HALF_W, "inside" if abs(gx) < CAR_HALF_W else "OUTSIDE"))


if __name__ == "__main__":
    main(*(sys.argv[1:]))
