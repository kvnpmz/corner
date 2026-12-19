"""Where the pistol take stands at the curb.

The take (`library/props/marv_pistol`) has Marv's right forearm built in and points along its
own +X. Its isolated plate and lens sit further up the same line from Marv's right shoulder to
the top of the egg's arc, so the ray from the muzzle at the flash goes through the egg and on
into open sky. In the first frames of the insert the arm is still extending up that line.
"""

from functools import lru_cache

import numpy as np
from model import A, norm, ry, rz

import layout
import marv_pistol
import story

REACH = 0.99  # the take's shoulder to muzzle
PLATE = 0.78  # translate the cropped insert and its lens together, clear of the cast
RISE = 4.0  # degrees the muzzle still has to climb when the insert begins
PUSH = 0.24  # metres the arm still has to extend up that line
SWING = 5.0  # frames it takes, so the pistol is still for one frame before the flash


def shoulder():
    x, z, heading = layout.STAND["M"]
    return A([x, 0.0, z]) + ry(heading) @ [-0.198, 1.48, 0.08]


def apex():
    """The top of the egg's arc: straight above the stranger's open mouth."""
    x, z, heading = layout.STAND["E"]
    return A([x, story.TOSS_HEIGHT, z]) + ry(heading) @ [0.0, 0.0, 0.09]


@lru_cache(None)
def _track():
    return marv_pistol._clip(marv_pistol.TAKE)[1]


@lru_cache(None)
def _aim():
    """Rotation of the take at the flash and the point of it that sits on the shoulder."""
    track = _track()
    way = norm(apex() - shoulder())
    heading = np.degrees(np.arctan2(way[0], way[2]))
    pitch = np.degrees(np.arcsin(way[1]))
    barrel = track[marv_pistol.PEAK, :3, 0]
    own = np.degrees(np.arcsin(barrel[1]))
    trim = ry(np.degrees(np.arctan2(barrel[2], barrel[0])))
    turn = ry(heading - 90) @ rz(pitch - own) @ trim
    muzzle = shoulder() + REACH * way
    origin = muzzle - turn @ track[marv_pistol.PEAK, :3, 3]
    return heading, pitch - own, trim, turn.T @ (shoulder() - origin)


def place(local):
    """Origin and rotation for `batch.at` at a local frame of the take."""
    heading, pitch, trim, pivot = _aim()
    start = marv_pistol.PEAK - story.CUT_IN
    still = 1 - story.smooth((local - start) / SWING)
    turn = ry(heading - 90) @ rz(pitch - RISE * still) @ trim
    way = norm(apex() - shoulder())
    return shoulder() - turn @ pivot + way * (PLATE - PUSH * still), turn


def ray(local):
    """Muzzle point and unit direction of fire at a local frame, in curb coordinates."""
    track = _track()
    at, turn = place(local)
    i = int(np.clip(local, 0, marv_pistol.FRAMES - 1))
    return at + turn @ track[i, :3, 3], norm(turn @ track[i, :3, 0])
