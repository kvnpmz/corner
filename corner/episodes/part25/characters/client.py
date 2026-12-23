"""C, the trainer's client. Heard once, seen only as a silhouette: a loose sweatshirt and her hair up.

The shared women's figure and painted pipeline, re-dressed. The silhouette in the window is drawn
from these proportions: a high bun, a baggy hooded top that hides the waist, leggings.
"""
import numpy as np
from model import A, mix
from ensemble import men, women
from ensemble.men import build, pose  # noqa: F401  (registry operations)
from ensemble.bones import SIDES

KEY = "C"
men.SEED[KEY] = 2512
TOP, CUFF, LEGS = "d7c7d9", "b9a8bd", "2b2733"


def paint(key):
    return women.paint(key)


def cast(key, materials):
    return women.cast(key, materials)


def dress(m, man, p):
    locks = man.key + "locks"
    with m.at(p["H"], p["R"]["head"]):
        # Hair drawn back and up into a bun.
        m.ball([0, 0.035, -0.015], [0.098, 0.1, 0.108], "8c5a3e", locks, 12, 0.8, 3)
        m.ball([0, 0.152, -0.05], [0.052, 0.05, 0.052], "8c5a3e", locks, 10, 0.8, 3)
    S, C, P, R = p["S"], p["C"], p["P"], p["R"]
    a = np.arange(20) * np.pi / 10

    def hoop(o, r, w, h):
        return o + np.stack([w * np.sin(a), a * 0, h * np.cos(a)], 1) @ r.T

    hip = P["root"] + R["root"] @ [0, 0.02, 0.044]
    body = [
        hoop(hip + C @ [0, -0.06, 0], C, 0.205, 0.15),
        hoop(mix(hip, S, 0.4), C, 0.215, 0.158),
        hoop(S + C @ [0, -0.15, 0.03], C, 0.215, 0.15),
        hoop(S + C @ [0, -0.05, 0.03], C, 0.2, 0.13),
        hoop(S + C @ [0, 0.035, 0.02], C, 0.09, 0.075),
    ]
    m.rings(A(body), TOP, "cloth", 0.78, 8, (1.6, 1.3))
    for s, side in SIDES:
        sh, el, w = (P[n + "." + side] for n in ("upperarm01", "lowerarm01", "wrist"))
        m.tube([S + C @ [s * 0.13, -0.01, 0.0], sh, mix(sh, el, 0.5), el, mix(el, w, 0.6), w],
               [0.07, 0.075, 0.072, 0.066, 0.06, 0.045], TOP, "cloth", 9, 0.78, 8)
        m.tube([mix(el, w, 0.85), w], 0.041, CUFF, "rib", 8, 0.6, 8)
        k, foot = P["lowerleg01." + side], P["foot." + side]
        top = P["upperleg01." + side] if "upperleg01." + side in P else mix(hip, k, 0.1)
        m.tube([top, k, mix(k, foot, 0.5), foot], [0.075, 0.055, 0.045, 0.034], LEGS, "cloth", 8, 0.7, 8)
