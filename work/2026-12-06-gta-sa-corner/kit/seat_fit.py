"""seat_fit.py - fit the seated pose to the car's OWN cabin (evidence/cabin_rays.txt).

    python3 kit/seat_fit.py

The cabin, measured on car/car_body.glb by vertical rays at the seat lines: floor-pan top
FLOOR_Y, roof underside ROOF_Y over the seats (z <= 0; it falls to 1.148 at z +0.2).  A seated
figure from kit/animate.py's rig has hip->crown 0.876 m (C1), so its hip can be at most
ROOF_Y - CLEAR - crown_above_hip.  The legs must then reach FORWARD, not down: this solves the
thigh and shin angles (rig x-rotations, same sign convention as animate.SIT) so that the skinned
soles sit on the pan and the crown clears the roof, on the actual skinned mesh of the tallest
seated man (carl, 1.82 m).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "scratch"))

FLOOR_Y = 0.254       # floor-pan top (evidence/cabin_rays.txt, both seat lines, z -0.8..+1.2)
ROOF_Y = 1.219        # roof underside at z 0 over the seats
CLEAR = 0.015         # crown under the roof

def measure(fig, thigh, shin, foot, recline=None):
    import cast
    import cast_export_local as CE
    legs = (thigh, shin, foot) if recline is None else (thigh, shin, foot, recline)
    M = CE.seated_matrices(fig, legs=legs)
    V = CE.skin_blend(fig, M)
    shoe = np.zeros(len(V), bool)
    shoe[np.unique(fig.F[fig.FM == cast.MATIDX["shoe"]])] = True
    names = [b[0] for b in cast.BONES]
    hip = float(M[names.index("hips")][1, 3])
    return hip, float(V[:, 1].min()), float(V[:, 1].max()), float(V[shoe, 2].max()), float(V[shoe, 1].min())

def solve(name="carl", height=1.82):
    """the LOWEST vertex (not just the soles) on the pan and the crown under the roof.  Among the
    fits: the soles nearest the pan (feet forward on the floor, not a V-sit - the first solve
    scored hip height and raised the feet above the hips, scratch/swap/sit), then the least
    recline, then the highest hip."""
    import cast
    fig = cast.Figure(name, height=height)
    fig.assemble()
    best = None
    for recline in np.arange(0.0, 30.1, 2.0):          # +: leans BACK (render-verified)
        for thigh in np.arange(70.0, 110.1, 4.0):
            for shin in np.arange(-60.0, 0.1, 4.0):
                hip, low, crown, toe, soles = measure(fig, thigh, shin, 0.0, recline)
                lift = FLOOR_Y - low
                if crown + lift > ROOF_Y - CLEAR:
                    continue
                gap = round((soles + lift - FLOOR_Y) * 100.0)        # cm off the pan
                cand = (gap, recline, -(hip + lift), thigh, shin, recline, hip + lift,
                        crown + lift, toe, soles + lift)
                if best is None or cand[:3] < best[:3]:
                    best = cand
    return None if best is None else best[1:]

if __name__ == "__main__":
    b = solve()
    if b is None:
        print("NO FIT within recline +-30 deg: the seated body does not fit floor %.3f / roof %.3f"
              % (FLOOR_Y, ROOF_Y))
        sys.exit(1)
    _, _, th, sh, rc, hip, top, toe, soles = b
    print("thigh %.0f  shin %.0f  recline %+.0f  -> hip y %.3f  crown y %.3f (roof %.3f)  soles y %.3f  toe z %+.3f"
          % (th, sh, rc, hip, top, ROOF_Y, soles, toe))
