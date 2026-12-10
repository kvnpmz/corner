"""seat_solve.py - sweep seated leg/recline angles against the coupe cabin, on the skinned mesh.

Fast path: no glb rebuild.  Crown is taken from the hair shell (the top of the figure), soles
from the body verts; the spare out-of-body vertex in body.npz (rest y ~ -8.45) is excluded.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
from rig import Rig
from poses import POSES

FLOOR_Y = 0.254
SEAT_Y = 0.310
ROOF_Y = 1.219
TARGET = 1.200

_bd = np.load(os.path.join(ROOT, 'blend', 'body.npz'))
v, _F = _bd['v'], _bd['f']
hd = np.load(os.path.join(ROOT, 'blend', 'hair.npz'))
rig = Rig(v)
body = np.zeros(len(v), bool)
if False:
    pass
body = np.zeros(len(v), bool); body[np.unique(_F)] = True
base = dict(POSES['sit_car'])

def measure(thigh, shin, foot, recline, extra=None):
    p = dict(base)
    p.pop('upperleg01.L'); p.pop('upperleg01.R'); p.pop('lowerleg01.L'); p.pop('lowerleg01.R')
    p.pop('foot.L'); p.pop('foot.R')
    for sd, sgn in (('L', -1), ('R', 1)):
        p[f'upperleg01.{sd}'] = (thigh, 0, 4 * sgn)
        p[f'lowerleg01.{sd}'] = (shin, 0, 0)
        p[f'foot.{sd}'] = (foot, 0, 0)

    for b in ('spine01', 'spine02', 'spine03'):
        p[b] = (-recline, 0, 0)
    if extra:
        p.update(extra)
    vp = rig.pose(v, p) * 0.1
    hip = rig.hp['upperleg01.L'][1] * 0.1
    near = np.abs(vp[:, 2] - 0.0) < 0.22
    butt = float(vp[body & near, 1].min())
    soles = float(vp[body, 1].min())
    R, h0, h1 = rig.rw['head'], rig.head['head'], rig.hp['head']
    hv = ((hd['v'] - h0) @ R.T + h1) * 0.1
    crown = max(float(vp[body, 1].max()), float(hv[:, 1].max()))
    return hip, soles, crown, butt

if __name__ == '__main__':
    rows = []
    for recline in range(0, 41, 4):
        for thigh in range(-104, -75, 4):
            for shin in range(0, 61, 6):
                hip, soles, crown, butt = measure(thigh, shin, 0, recline)
                crown_car = crown - butt + SEAT_Y
                if crown_car > TARGET - 0.01:
                    continue
                rows.append((abs(hip - soles - 0.16), recline, thigh, shin,
                             hip - butt, crown - hip, crown_car))
    rows.sort()
    print('recline thigh shin | hip-over-soles crown-above-hip crown-in-car gap')
    for r in rows[:10]:
        _, rec, th, sh, hs, ch, cc = r
        print(f'  {rec:3d}   {th:4d}  {sh:3d} | {hs:.3f}  {ch:.3f}  {cc:.3f}  {ROOF_Y - cc:+.3f}')
    if not rows:

        best = min(((measure(th, sh, 0, rec), rec, th, sh)
                    for rec in range(0, 41, 4) for th in range(-104, -75, 4) for sh in range(0, 61, 6)),
                   key=lambda t: t[0][2] - t[0][3] + SEAT_Y)
        (hip, soles, crown, butt), rec, th, sh = best
        print(f'NO FIT. closest: recline {rec} thigh {th} shin {sh} -> crown in car {crown - butt + SEAT_Y:.3f}')
