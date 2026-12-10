"""hand_solve.py - find upper/lower arm angles that put a wrist on a target point.

    python3 kit/hand_solve.py L 0.19 0.50 0.24      target in model coords (metres)

Grid search on the pose in poses.py's `sit_car`, scored on wrist distance plus a penalty for an
elbow that swings away from the torso (the brief: upper arms close to the body).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
from rig import Rig
from poses import POSES

v = np.load(os.path.join(ROOT, 'blend', 'body.npz'))['v']
rig = Rig(v)
base = dict(POSES['sit_car'])

if __name__ == '__main__':
    side = sys.argv[1]
    target = np.array([float(x) for x in sys.argv[2:5]])
    rows = []
    for ux in range(-80, 21, 10):
        for uz in range(-50, 51, 10):
            for lx in range(-110, 21, 15):
                for lz in range(-70, 41, 15):
                    p = dict(base)
                    p[f'upperarm01.{side}'] = (ux, 0, uz)
                    p[f'lowerarm01.{side}'] = (lx, 0, lz)
                    p[f'wrist.{side}'] = (0, 0, 0)
                    rig.pose(v, p, skin=False)
                    w = rig.bone_tip(f'wrist.{side}') * 0.1
                    elbow = rig.hp[f'lowerarm01.{side}'] * 0.1
                    away = max(0.0, abs(elbow[0]) - 0.34) + max(0.0, elbow[2] - 0.34)
                    rows.append((np.linalg.norm(w - target) + 1.6 * away, ux, uz, lx, lz, w, elbow))
    rows.sort(key=lambda t: t[0])
    for e, ux, uz, lx, lz, w, el in rows[:6]:
        print(f'score {e:.3f} upper=({ux},{uz}) lower=({lx},{lz}) '
              f'wrist=({w[0]:+.2f},{w[1]:+.2f},{w[2]:+.2f}) elbow=({el[0]:+.2f},{el[1]:+.2f},{el[2]:+.2f})')
