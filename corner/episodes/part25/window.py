"""The client's front room behind the sheer curtain. The trainer and the client are posed here
and seen only as their shadows on the curtain (stakeout.shadow).

Room space: the curtain is the plane z=0, the street is toward +z and x is the viewer's right.
ROOM turns it into street space about the point under the window's centre on the room floor.
"""
import numpy as np
from model import A, ry, norm
from ensemble import hands
from motion import ease as e
import blocking as b

ROOM = ry(180)                     # room x -> street -X (the car's right), room z -> street -Z (toward the car)
FLOOR = 0.25                       # the ground-floor room sits a step above the pavement


def origin():
    return A([b.WINDOW[0], FLOOR, b.WINDOW[2] + b.CURTAIN_DEPTH])


def arms(k, p, c):
    """Arms in room space: overhead in the stretch, then the trainer's hands to her top."""
    S, C = p["S"], p["C"]
    s, r = c["stretch"], c["reach"]
    out = {}
    for side, sx in (("L", 1), ("R", -1)):
        down = hands.hang(p, sx)
        up = hands.spec(S + C @ [0.16 * sx, 0.6, 0.05], C @ [sx, 0.1, -0.3], C @ norm(A([0.15 * sx, 1, 0.1])),
                        C @ [-sx, 0, 0.1], "flat")
        move = hands.blend(down, (s, up, [0.0, 0.08, 0.06]))
        if k == "T" and r > 0:
            grab = hands.spec(S + C @ [0.11 * sx, -0.36, 0.5], C @ [sx * 0.8, -0.6, -0.2],
                              C @ norm(A([-0.25 * sx, -0.15, 1])), C @ [-sx, 0.1, 0], "hold")
            move = hands.blend(move, (r, grab, [0.0, 0.05, 0.08]))
        out[side] = move
    hands.repose(p, out)


def pose(k, row, f):
    c = dict(zip(b.COLUMNS, row))
    p = hands.body(c, f)
    arms(k, p, c)
    b.transform(p, ROOM, origin())
    p["c"] = c
    return p
