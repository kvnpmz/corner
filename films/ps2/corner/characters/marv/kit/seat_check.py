"""seat_check.py - does a seated pose fit the coupe cabin?

    python3 kit/seat_check.py [pose]

Reads the pose's exported glb (the geometry the render draws: body + hair + eyes) and the rig's
hip, then places the figure two ways and reports the crown against the roof underside (1.219):
  * soles on the floor pan 0.254   - the corner film's gate convention
  * buttocks on the seat cushion 0.310 - what pose_sit_car.tsx actually does
"""
import os
import sys

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
from rig import Rig
from poses import POSES

FLOOR_Y = 0.254
SEAT_Y = 0.310
ROOF_Y = 1.219
TARGET = 1.200
GLB = 'media/hero_{pose}.glb'

def metrics(pose):
    scene = trimesh.load(os.path.join(ROOT, GLB.format(pose=pose)))
    V = np.concatenate([g.vertices for g in scene.geometry.values()])
    v = np.load(os.path.join(ROOT, 'blend', 'body.npz'))['v']
    rig = Rig(v)
    rig.pose(v, POSES[pose], skin=False)
    hip = rig.hp['upperleg01.L'][1] * 0.1
    soles, crown = float(V[:, 1].min()), float(V[:, 1].max())
    butt = float(V[np.abs(V[:, 2]) < 0.22, 1].min())
    return dict(hip=hip, soles=soles, butt=butt, crown=crown, crown_above_hip=crown - hip,
                crown_on_pan=crown - soles + FLOOR_Y, crown_on_seat=crown - butt + SEAT_Y)

if __name__ == '__main__':
    pose = sys.argv[1] if len(sys.argv) > 1 else 'sit_car'
    m = metrics(pose)
    print(f"{pose}: crown-above-hip {m['crown_above_hip']:.3f}")
    for name, key in (('soles on pan ', 'crown_on_pan'), ('butt on seat ', 'crown_on_seat')):
        c = m[key]
        print(f"  {name}: crown y {c:.3f}  roof {ROOF_Y:.3f}  gap {ROOF_Y - c:+.3f}  "
              f"({'FITS' if c < TARGET else 'TOO TALL'})")
