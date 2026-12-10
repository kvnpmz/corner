"""reach.py - solve shoulder/elbow angles that put a wrist at a target (rest-pose dm coords).

usage: python3 kit/reach.py POSE SIDE X Y Z     prints the four angles to paste into poses.py
"""
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import hero
from poses import POSES
from rig import Rig

pose, side = sys.argv[1], sys.argv[2]
target = np.array([float(a) for a in sys.argv[3:6]])
v, _ = hero.load_obj()
v = hero.apply_targets(v)
rig = Rig(v)
base = dict(POSES[pose])
sgn = 1 if side == "L" else -1


def place(q):
    p = dict(base)
    p[f"upperarm01.{side}"] = (q[0], q[1], q[2])
    p[f"lowerarm01.{side}"] = (q[3], q[4], 0)
    rig.pose(v, p, skin=False)
    return rig.hp[f"wrist.{side}"], rig.hp[f"lowerarm01.{side}"]


def cost(q):
    wrist, elbow = place(q)
    c = np.sum((wrist - target) ** 2)
    c += 4 * max(0, elbow[1] - 4.4) ** 2
    c += 4 * max(0, 1.75 - elbow[0] * sgn) ** 2
    c += 1e-4 * np.sum(np.array(q) ** 2)
    return c


best = min((minimize(cost, q0, method="Nelder-Mead", options={"maxiter": 4000}) for q0 in
            ([-40, 0, 20 * -sgn, -20, 40], [-60, 20, 30 * -sgn, 0, 60], [-30, -20, 10 * -sgn, -40, 20])),
           key=lambda r: r.fun)
q = best.x
w, e = place(q)
print(f'"upperarm01.{side}": ({q[0]:.0f}, {q[1]:.0f}, {q[2]:.0f}), "lowerarm01.{side}": ({q[3]:.0f}, {q[4]:.0f}, 0),')
print("wrist", w.round(2), "elbow", e.round(2), "err", round(float(np.linalg.norm(w - target)), 3))
