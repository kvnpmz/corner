"""What happens when in Hard Boiled, read off the compiled edit.

`plan(shots, beats, events)` turns the board into the handful of frames the staging, the sound
and the tests all need: when the egg is bitten, handed over, pocketed, tossed and shot, when the
bus brakes and stops, when the coupe leaves. Nothing here re-times the film. It only names
frames the cue file already fixed, and derives motion that must agree with them.
"""

from math import pi, sin
from types import SimpleNamespace

import numpy as np

import layout
import marv_pistol

CUT_IN = 6  # frames of the pistol insert before the flash
BUS_SPEED = 7.6  # metres a second
TOSS_HEIGHT = 4.62  # the top of the egg's arc above the pavement
TOSS_AT = 15  # frames into the throw shot at which the egg leaves his hand (the toss cue's peak)
HAZARD = 38  # frames in one blink of the hazard lamps


def smooth(x):
    x = min(1.0, max(0.0, float(x)))
    return x * x * (3 - 2 * x)


def plan(shots, beats, events):
    """Named frames and motion tracks for one compiled edit."""
    shot = {s["id"]: s for s in shots}
    line = {e["id"]: e for e in events}
    n = shots[-1]["end"]
    k = SimpleNamespace(n=n, shot=shot, line=line, beats=beats)
    k.place = np.array([s["set"] for s in shots for _ in range(s["duration"])])
    k.bus_end = shot["curb"]["start"]
    k.face = shot["last"]["start"]  # Marv and Gus have turned to watch him by the time the film looks back
    k.car_start = shot["ride"]["start"]
    # The eggs.
    k.bite = beats["bite"]["peak"]
    k.take = beats["take"]["peak"]
    k.tucked = beats["tuck"]["peak"]
    k.dip = beats["dip"]["peak"]
    k.release = beats["toss"]["peak"]
    k.flash = shot["insert"]["start"] + CUT_IN
    k.pistol = k.flash - marv_pistol.PEAK  # world frame of the take's local frame 0
    k.fetch = beats["fetch"]["peak"]
    k.crack = beats["rap"]["peak"]
    # The two gas sounds and the PA.
    k.gas = (beats["gas1"]["peak"], beats["gas2"]["peak"])
    k.click = line["off"]["start"] - 7
    # The bus slows through the driver's line and stands still before the doors open.
    brake, stop = line["off"]["start"] + 28, shot["doors"]["start"] + 4
    speed = np.array([BUS_SPEED * (1 - smooth((f - brake) / (stop - brake))) for f in range(n)])
    k.brake, k.stop = brake, stop
    k.bus_speed = speed
    k.bus_distance = 40.0 + np.cumsum(speed) / 30
    slowing = -np.gradient(speed) * 30
    k.lurch = np.convolve(slowing, np.ones(5) / 5, mode="same")
    k.doors = shot["doors"]["start"] + 6  # the leaves start to fold
    # The coupe pulls out during the last curb shot, then drives.
    k.pull = shot["pull"]["start"]
    return k


def door(k, f):
    """How far the bus doors have folded open, 0 to 1."""
    return smooth((f - k.doors) / 16)


def hazard(f):
    """The hazard lamps at the curb: on for the first half of each blink."""
    return 1.0 if (f % HAZARD) < HAZARD // 2 else 0.0


def sway(f, phase=0.0):
    """The cabin's roll as the bus runs, in degrees, before it is scaled by speed."""
    return 0.62 * sin(0.21 * f + phase) + 0.38 * sin(0.083 * f + 1.7 + phase) + 0.2 * sin(0.47 * f + 0.6)


def strap(k, f, i):
    """One hanging strap's angle fore and aft, in degrees."""
    run = k.bus_speed[min(f, k.n - 1)] / BUS_SPEED
    swing = 5.5 * run * sin(0.19 * f + 1.3 * i) + 2.0 * run * sin(0.43 * f + 0.7 * i)
    return swing + 4.4 * k.lurch[min(f, k.n - 1)] + _ring(k, f, i)


def _ring(k, f, i):
    """The straps swing on after the bus has stopped."""
    t = (f - k.stop) / 30
    if t <= 0:
        return 0.0
    return -11 * np.exp(-1.5 * t) * sin(5.2 * t + 0.25 * i)


def lean(k, f):
    """Degrees the riders tip forward as the bus brakes, with a small rock back at the stop."""
    t = (f - k.stop) / 30
    back = -2.4 * np.exp(-3.0 * t) * sin(7.5 * t) if t > 0 else 0.0
    return 1.9 * k.lurch[min(f, k.n - 1)] + back


def car_distance(k, f):
    """Metres the coupe has driven since the ride began."""
    return 300.0 + layout.CAR_SPEED * (f - k.car_start) / 30 + 0.8 * sin(0.019 * (f - k.car_start))


def steering(k, f):
    """Small corrections at the wheel on a straight street, in degrees of front steer."""
    t = f - k.car_start
    return 0.55 * sin(0.041 * t) + 0.3 * sin(0.093 * t + 1.1)


def pull_out(k, f):
    """The coupe leaving the kerb: its position, heading in degrees and steer, in curb coordinates."""
    t = max(0.0, (f - k.pull - 6) / 30)
    along = 0.5 * 2.3 * min(t, 2.2) ** 2 + (2.3 * 2.2 * (t - 2.2) if t > 2.2 else 0.0)
    out = 2.75 * smooth(along / 9.5)
    heading = np.degrees(np.arctan2(2.75 * 6 * (along / 9.5) * (1 - along / 9.5) / 9.5 if along < 9.5 else 0.0, 1.0))
    at = layout.COUPE_AT + [out, 0.0, along]
    return at, heading, 0.9 * heading, along


def eggs(k, f):
    """Where the three eggs of the story are at frame f.

    first  the one the stranger is eating on the bus
    gift   the one Gus takes, pockets and later cracks
    last   the one that is tossed and shot
    """
    state = {}
    if f < k.bus_end:
        state["first"] = ("stranger hand", "bitten" if f >= k.bite else "peeled")
    else:
        state["first"] = ("eaten", None)
    if f < k.take:
        state["gift"] = ("bag", "shell")
    elif f < k.tucked:
        state["gift"] = ("gus hand", "shell")
    elif f < k.fetch:
        state["gift"] = ("gus pocket", "shell")
    else:
        state["gift"] = ("gus hand", "cracked" if f >= k.crack else "shell")
    if f < k.dip:
        state["last"] = ("bag", "peeled")
    elif f < k.release:
        state["last"] = ("stranger hand", "peeled")
    elif f < k.flash:
        state["last"] = ("air", "peeled")
    else:
        state["last"] = ("burst", None)
    return state


def in_bag(k, f):
    return sum(1 for where, _ in eggs(k, f).values() if where == "bag")
