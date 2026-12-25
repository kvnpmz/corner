"""Car-space business. The two men keep their own solved poses through the inserts."""
import numpy as np
from business import GRIPS
from directions import when
from ensemble import hands, perform
from model import A, X, Y, Z, mix, norm, rx, ry, rz
from motion import ease, pulse
from pink_coupe import fittings
import marv_pistol

# Centre of certificate. Hinge along its left edge, text facing the reader (-Z).
def folder(f):
    lower = ease(f, "line.question.start-16", "line.question.start+14")
    reset = ease(f, "line.rhyme.end-2", "line.example.start+3")
    drift = np.sin(f * .048)
    down = lower - reset
    return (A([-.446, .839 + .002*drift - .082*down, .171 - .045*down]),
            ry(-7) @ rx(39 + 14*down + drift) @ rz(-3 + 6*down))


def reader(p, f):
    origin, rotation = folder(f)
    pinch = GRIPS["pinch"]
    right = hands.touching("R", origin + rotation @ [-.106, -.068, 0],
                           [-.54, -1, -.3], [.24, .32, 1], [1, .15, -.18],
                           pinch["shape"], pinch["point"])
    lift = ease(f, "cue.recoil.peak-16", "cue.recoil.peak+6")
    wrist = mix([-.075, .66, .133], [-.092, .908, .145], lift)
    left = hands.spec(wrist, mix([.55,-1,-.38], [.872,-.634,-.39], lift),
                      [-.14, -.07+.39*lift, 1], [-.55,-1,0], "loose")
    return hands.repose(p, {"R":right, "L":left})


# Axis of the front wheel, and a point in the rubber, low and forward of the fork.
FRONT = A([4.03, .245, .56])
TARGET = FRONT + [-.045, -.082, .19]


def pistol(f):
    """Muzzle moves through the window. Only the left wrist follows this transform."""
    t = f - when("moment.report")
    extend = ease(t, -21, -5)
    kick = ease(t, 0, 2) - ease(t, 2, 10)
    muzzle = A([1.265 - .402*(1-extend) - .042*kick, 1.14 + .054*kick, .006])
    axis = norm(TARGET - muzzle)
    side = norm(np.cross(axis, Y))
    turn = np.column_stack((axis, np.cross(side,axis), side)) @ rz(12*kick + 11*(1-extend))
    return muzzle - turn @ marv_pistol.MUZZLE, turn


def driver(p, f):
    at, rot = pistol(f)
    grip = GRIPS["pistol"]
    arm = hands.spec(at + rot @ grip["wrist"], [.18, -.16, 1],
                     rot @ grip["fwd"], rot @ grip["palm"], grip["shape"])
    return hands.repose(p, {"L":arm})


def rider(key, f, values, shot):
    p = hands.body(values, f)
    shooting = shot == "hand" and key == "M"
    fittings.in_car(p, driver=key == "M" and not shooting)
    if key == "G":
        return reader(p, f)
    if shooting:
        return driver(p, f)
    return p
