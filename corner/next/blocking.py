"""Hard Boiled: where each actor is, how he rides the bus, the stranger's chewing, and the cameras.

`next/cues.json` directs the scene. This file holds what a cue cannot: the place each row starts
from, the sway of the bus, breath, states that hold across several shots, and the stranger's
silent jaw. A cue on the `mark` channel moves nothing. It names the frame where one of those
held states turns: Marv's hand leaving his ear, going into his jacket and coming out empty, the
stranger's step off the bus and the moment he starts to close his mouth, Marv's turn to go,
Gus starting to peel and Marv's fingers going back to the earpiece.
"""

from math import cos, pi, sin
from pathlib import Path

import numpy as np
from directions import COLUMNS as RIG, read, resolve

import marv_pistol

import acting
import gun
import layout
import story

HERE = Path(__file__).resolve().parent
COLUMNS = list(RIG) + acting.EXTRA + ["bulge", "gas", "mark"]
INDEX = {name: i for i, name in enumerate(COLUMNS)}
CHEW = 10.5  # frames in one chew
_cache = {}


def inputs():
    return marv_pistol.inputs()


def plan(events):
    key = tuple((e["id"], e["start"], e["end"]) for e in events)
    if key not in _cache:
        _cache.clear()
        board, beats, _ = resolve(read(HERE / "cues.json"), events, COLUMNS)
        _cache[key] = story.plan(board["shots"], beats, events)
    return _cache[key]


def smooth(x):
    return story.smooth(x)


def chewing(k, f):
    """The stranger's jaw and the mouthful in his cheek, from the bite to the offer."""
    since = f - (k.bite + 6)
    full = smooth((f - k.bite + 1) / 4) * (1 - 0.55 * smooth((f - k.bite - 120) / 90))
    if since < 0:
        open_bite = smooth((f - k.bite + 10) / 7) * (1 - smooth((f - k.bite + 1) / 5))
        return .93 * open_bite, full, 0.0
    offer = k.beats["offer"]
    paused = smooth((f - offer["start"]) / 8) * (1 - smooth((f - offer["end"]) / 10))
    swing = 0.5 - 0.5 * cos(2 * pi * since / CHEW)
    # Two chews, a small rest, and round again: a man in no hurry.
    rest = 1 - 0.75 * smooth((since % (CHEW * 5) - CHEW * 3.6) / (CHEW * 0.5)) * smooth(
        (CHEW * 4.9 - since % (CHEW * 5)) / (CHEW * 0.4))
    amount = swing * rest * (1 - paused)
    return 0.30 * amount, full, amount


def base(actor, f, events, speech):
    k = plan(events)
    row = np.zeros(len(COLUMNS))

    def put(**values):
        for name, value in values.items():
            row[INDEX[name]] += value

    place = k.place[f]
    put(lcurl=0.3, rcurl=0.3)
    if actor == "D":
        put(seat=1, y=layout.SEAT_Y)
        return row
    q = {"M": 0.0, "G": 2.1, "E": 4.0}[actor]
    breath = sin(0.105 * f + q)
    jaw = float(speech[0])
    if place == "bus":
        run = k.bus_speed[f] / story.BUS_SPEED
        roll = story.sway(f, q) * run
        fore = story.lean(k, f)
        back = {"M": -3.0, "G": -8.5, "E": -5.5}[actor]
        put(seat=1, x=layout.SEATS[actor] + 0.0035 * roll, y=layout.SEAT_Y + 0.002 * run * sin(0.53 * f + q),
            z=layout.SEAT_Z + 0.004 * fore, bx=back + fore + 0.3 * breath, bz=0.95 * roll,
            roll=0.45 * roll, pitch=0.75 * fore + 1.3 * jaw + 0.25 * sin(0.127 * f + q),
            yaw=0.4 * sin(0.096 * f + q))
        if actor == "M":
            down = k.beats["earDown"]["peak"]
            put(ear=1 - smooth((f - down + 8) / 16), brow=-0.42, blink=0.18, pitch=-1.0, bz=-1.5)
        elif actor == "G":
            hold = smooth((f - k.take - 3) / 9) if f < k.tucked else 0
            put(blink=0.2, smile=0.06, pitch=1.5, lift=hold, bz=6.5)
        else:
            jaw_open, full, amount = chewing(k, f)
            put(chew=jaw_open, bulge=full, smile=0.22 + 0.10 * amount, brow=0.12 + 0.22 * amount,
                pitch=3.0 + 1.3 * amount, round=0.3 * amount * (1 - amount), gazeY=-6.0, blink=0.14,
                roll=1.2 * sin(pi * (f - k.bite) / CHEW) * min(1.0, amount * 3))
    elif place == "curb" and (actor == 'E' or f < k.pull):
        x, z, heading = layout.STAND[actor]
        y = layout.STAND_Y
        watching = f >= k.face  # until then Marv and Gus have their backs to the bus
        if actor == "E":
            step = k.beats["step"]["peak"]
            down = 1 - smooth((f - step) / 38)
            if down > 0:
                pelvis, _ = acting.step_down(1 - down)
                x, y, z = pelvis
            if f >= k.pull:
                x, z, heading = layout.WAIT
            put(down=down)
            wait = smooth((f - k.release - 2) / 9) * (1 - smooth((f - k.beats["close"]["peak"]) / 30))
            peer = 1.0 if f >= k.pull else 0.0
            c_lift = smooth((f - k.dip - 10) / 12) * (1 - smooth((f - k.release + 14) / 8))
            put(gape=wait, pitch=-55 * wait + 36 * peer, bx=-5.5 * wait + 7 * peer, smile=0.2 * (1 - wait) - 0.12 * peer,
                gazeY=26 * wait - 15 * peer + 17 * c_lift, peer=peer, brow=0.25 * wait + 0.3 * peer, blink=0.1)
        if actor in "MG" and not watching:
            # Seen from the pavement with the bus behind them, Gus is still on Marv's right.
            z = layout.STAND["G" if actor == "M" else "M"][1]
        if actor in "MG":
            see_egg = smooth((f - k.dip - 7) / 9) * (1 - smooth((f - k.release + 14) / 8))
            put(gazeX=(-19 if actor == "M" else 6) * see_egg, gazeY=8 * see_egg)
        if actor == "M":
            if not watching:
                heading = -heading
            turn = smooth((f - k.beats["go"]["peak"] + 10) / 11)
            heading -= 50 * turn
            put(gazeX=-18 * turn, gazeY=-4 * turn)
            x += 0.05 * turn
            z += 0.10 * turn
            reach = smooth((f - k.beats["draw"]["peak"] + 11) / 11) * (1 - smooth((f - k.beats["empty"]["peak"] + 13) / 13))
            put(draw=reach, brow=-0.32, blink=0.14, by=-7 * reach, pitch=-1.5)
        if actor == "G":
            # A little toward Marv, whichever way they face.
            heading = heading + 6.0 if watching else -heading - 6.0
            put(blink=0.2, smile=0.05)
        put(seat=0, x=x + 0.004 * sin(0.05 * f + q), y=y + 0.0025 * breath, z=z, hips=heading, by=heading,
            yaw=heading + 0.5 * sin(0.083 * f + q), bx=0.35 * breath, pitch=1.2 * jaw + 0.3 * sin(0.11 * f + q),
            lx=x, ly=0.85, lz=z, rx=x, ry=0.85, rz=z)
    elif actor == "E":
        # He stays at the bus stop. Nothing of him rides in the coupe.
        x, z, heading = layout.WAIT
        put(seat=0, x=x, y=layout.STAND_Y, z=z, hips=heading, by=heading, yaw=heading, lx=x, ly=0.85, lz=z, rx=x,
            ry=0.85, rz=z, peer=1.0)
    else:
        driver = actor == "M"
        x = layout.CAR_SEATS[actor]
        steer = story.pull_out(k, f)[2] if f < k.car_start else story.steering(k, f)
        from cabin import HIP
        put(seat=1, x=x, y=HIP[1], z=HIP[2], bx=-13 + 0.21 * breath, pitch=2 + 1.5 * jaw + 0.3 * sin(0.127 * f + q)
            + 0.14 * sin(0.66 * f), yaw=0.42 * sin(0.096 * f + q), roll=0.21 * sin(0.106 * f + q) - 0.4 * steer,
            gazeX=0.32 * sin(0.124 * f), gazeY=0.24 * sin(0.15 * f), lx=x + 0.2, ly=0.74, lz=0.13, rx=x - 0.2,
            ry=0.74, rz=0.13)
        if driver:
            up = k.beats["earUp"]["peak"]
            put(ear=smooth((f - up + 13) / 13), brow=-0.3, blink=0.14)
        else:
            held = smooth((f - k.fetch) / 9)
            peel = smooth((f - k.beats["peel"]["peak"]) / 12)
            # He slides a little forward on the seat as he leans in to the dashboard, and back.
            slide = smooth((f - k.crack + 13) / 11) * (1 - smooth((f - k.crack - 13) / 14))
            put(lift=held, peel=peel, smile=0.1 + 0.16 * peel, blink=0.2, pitch=13 * peel, gazeY=-17 * peel, z=0.07 * slide)
    return row


def camera(f, shot):
    """Eye, aim and vertical field of view. The bus and the coupe carry their cameras with them."""
    key = shot["id"]
    t = (f - shot["start"]) / max(1, shot["duration"] - 1)
    e = t * t * (3 - 2 * t)
    A = np.asarray
    drift = A([0.004 * sin(0.071 * f), 0.003 * sin(0.093 * f + 1.0), 0.0])
    cz = layout.COUPE_AT[2]
    # The bus.
    if key == "hook":
        return A([0.70 + 0.03 * e, 1.205, 1.32 - 0.07 * e]) + drift, A([0.905, 1.165, 0.0]), 29.0 - 1.0 * e
    if key == "call":
        return A([0.74, 1.17, 2.62 - 0.08 * e]) + drift, A([0.752, 1.00, 0.0]), 37.0
    if key == "source":
        return A([0.50 - 0.04 * e, 1.13, 1.12]) + drift, A([-0.525, 1.012, 0.055]), 36.5
    if key == "react":
        return A([-0.06, 1.24, 1.22 - 0.05 * e]) + drift, A([0.80, 1.185, 0.0]), 40.0
    if key == "aisle":
        return A([-0.100, 1.52, 4.05 - 0.12 * e]) + drift, A([0.30, 1.0, -1.4]), 53.0
    if key == "across":
        return A([-0.72, 1.34, 0.82]) + drift, A([0.62, 0.99, -0.05]), 50.0
    if key == "pocket":
        return A([0.66, 1.2, 2.2 - 0.12 * e]) + drift, A([0.70, 1.07, 0.0]), 38.0
    if key == "pa":
        return A([0.0, 1.25, 3.9 - 0.2 * e]) + drift, A([0.0, 1.3, 0.0]), 60.0
    if key == "doors":
        return A([0.62, 1.28, 2.75]) + drift * (1 - e), A([-1.2, 1.02, 1.38]), 46.0
    # The curb.
    if key == "curb":
        return A([-8.92, 1.42, 1.50 - 0.04 * e]), A([-6.6, 1.36, 1.42]), 54.0
    if key == "last":
        return A([-6.0, 1.3, 2.3 - 0.05 * e]), A([-4.9, 1.38 + 0.132 * e, 1.4]), 46.0
    if key == "sun":
        return A([-4.25, 2.02, 1.42]), A([-6.6, 1.72, 1.42]), 46.0
    if key == "throw":
        # Tilt up with the egg as it leaves his hand.
        up = story.smooth((f - shot["start"] - story.TOSS_AT + 2) / 14)
        return A([-5.95, 0.55, 2.55]), A([-5.06 + 0.16 * up, 1.75 + 1.48 * up, 1.39 + 0.04 * up]), 50.0
    if key == "burst":
        return A([-5.95, 0.55, 2.55]), A([-4.9, 2.9, 1.43]), 63.0
    if key == "reach":
        return A([-5.3, 1.5, 2.2]), A([-6.6, 1.38, 1.05]), 30.0
    if key == "insert":
        ray_at, _ = gun.ray(marv_pistol.PEAK)
        return ray_at + A([-0.12, -0.30, 1.50]), ray_at + A([-0.07, -0.06, 0.0]), 23.0
    if key in ("clear", "turn", "parked"):
        push = {"clear": 0.0, "turn": 0.12, "parked": 0.3}[key]
        eye = A([-4.6, 1.5, 2.6]) + push * A([-0.9, -0.03, -0.5]) + [0.0, 0.0, -0.05 * e]
        return eye, A([-6.68, 1.42, 1.36 + 0.5 * push]), 46.0 - 4 * push
    if key == "hold":
        return A([-6.2 + 0.1 * e, 1.44, 2.45 - 0.08 * e]), A([-4.94, 1.52, 1.43]), 30.0 - 1.5 * e
    if key == "reveal":
        return A([-1.75, 1.9, cz + 5.7 - 0.2 * e]), A([-2.9, 0.78, cz + 0.32]), 43.0
    if key == "pull":
        return A([-8.5, 0.42, -0.35]), A([-4.55, 1.22, 8.8 + 1.4 * e]), 57.0
    # The coupe.
    bob = 0.004 * sin(0.064 * f)
    if key == "ride":
        return A([0.06 - 0.03 * t, 1.285 + bob, 1.72 - 0.04 * t]), A([0.0, 1.048, -0.16]), 55.0
    if key in ("stung", "warn"):
        return A([0.34, 1.26 + bob, 1.50 - 0.03 * e]), A([0.37, 1.0, -0.39]), 27.0
    if key == "dash":
        return A([0.0, 1.275 + bob, 1.66]), A([-0.01, 1.035, -0.16]), 54.0
    if key == "crack":
        return A([0.05, 1.10, 0.10]), acting.RAP + A([0.03, 0.0, -0.02]), 40.0
    if key == "end":
        return A([0.03 - 0.03 * t, 1.29 + bob, 1.70 + 0.07 * e]), A([0.0, 1.05, -0.16]), 54.0 - 1.5 * e
    raise KeyError(key)
