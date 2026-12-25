"""Range 2 is on the X axis. Even on the bench the muzzle points east."""
import numpy as np
import marv_pistol
from directions import when
from model import rx, rz
from motion import ease, keys

PAPER = np.array([4.6, 1.56, 0.])
REPORTS = (39, 59, 79)


def inputs():
    return marv_pistol.inputs() + ['engine/fonts/Inter-Bold.ttf']


def relative(f):
    return f - when('line.gus.end')


def prop(name, f):
    t = relative(f)
    # Lift from the mat, level, extend, then recover to the same mark each time.
    up = ease(t, 14, 34)
    roll = 90 * (1 - ease(t, 15, 26))
    recoil = sum(keys(t-s, [(0, 0), (2, 1), (5, .46), (10, 0)])[0] for s in REPORTS)
    x = .505 + .19 * up - .044 * recoil
    y = 1.052 + .3883 * up + .038 * recoil
    return np.array([x, y, -.065*(1-up)]), rz(5*recoil) @ rx(roll)
