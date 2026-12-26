"""World positions for the three reports and Gus's sheet of paper."""
from math import sin
import numpy as np
from directions import when
from model import rx, ry, rz
from motion import ease, keys
import marv_pistol

BULL = np.array([5., 1.56, 0.])
GUS = np.array([-.91, 0., .92])
BENCH = np.array([.486, 1.054, -.072])
LINE = .298


def inputs():
    return marv_pistol.inputs() + ["engine/fonts/Inter-Bold.ttf"]


def reports():
    return tuple(when("moment."+key) for key in ("first", "second", "miss"))


def prop(name, f):
    if name == "poster":
        return poster(f)
    first, second, miss = reports()
    # Always parallel to the lane on the pad. The muzzle stays in the lane
    # even through the twitch just before the last report.
    flight = [(first, 0, 9, 34), (second, 34, 11, 36), (miss, 100, 12, 35)]
    up = 0.
    kick = 0.
    for hit, lead, hold, land in flight:
        t = f-hit
        raised = ease(t, -lead, -6) if lead else 1.
        up += raised - ease(t, hold, land)
        kick += keys(t, [(0,0),(2,1),(5,.35),(10,0)])[0]
    jerk = ease(f-miss, -5, 0) - ease(f-miss, 4, 14)
    pitch = 4.1*kick
    R = ry(-12.5*jerk) @ rz(pitch) @ rx(90*(1-ease(up,.03,.64)))
    x = .665 - .046*kick - .011*jerk
    pos = np.array([x, 1.4403 + .038*kick, .06*jerk])
    return BENCH + up*(pos-BENCH), R


def landing(f):
    p, R = prop("sidearm", f)
    nose = p + R @ marv_pistol.MUZZLE
    return nose + R[:,0] * ((BULL[0]-nose[0])/R[0,0])


def poster(f):
    # Tip the reward into the light so Marv can read it too.
    lift = ease(f, "line.traits.start-16", "line.traits.start+6")
    down = ease(f, "line.app.start-15", "line.app.start+4")
    show = ease(f, "line.found.end-7", "line.bill.start+10")
    read = ease(f, "line.reward.start-18", "line.reward.start+8")
    drop = ease(f, "line.steak.start", "line.steak.end")
    y = 1.337 + .054*lift - .19*down + .112*show - .126*drop
    y += .004*sin(f*.103) + .003*sin(f*.051)
    center = GUS + ry(110) @ [.006+.078*show, y, .404+.064*show]
    r = ry(-70+sin(f*.068)) @ rx(-22+6*read-10*down-55*show+18*drop) @ rz(-3+2*sin(f*.064))
    return center,r


def camera(f, shot):
    center, spin = poster(f)
    # Read over the hands. Keep even the widest view inside the gap
    # between paper and reader, and leave room below for the captions.
    which = shot["camera"]
    if which == "portrait":
        aim, eye, angle = [0,-.003,0],[.009,.014,.247],102
    elif which == "detail":
        aim, eye, angle = [0,.009,0],[-.006,.012,.225],83
    elif which == "offer":
        aim, eye, angle = [0,-.182,0],[.013,-.125,.211],106
    else:
        aim, eye, angle = [0,-.142,0],[-.043,-.155,.44],68
    return center+spin@eye, center+spin@aim, angle
