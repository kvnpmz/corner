"""Poses for Hard Boiled: seated on the bus, standing at the curb, belted in the coupe.

`pose(key, c, frame, place, others)` turns one compiled row (a dict of every column) into a
figure pose. The engine's seated and standing solve places the body. Both arms are then solved
again here from explicit targets, so a hand can leave its rest for an ear, an egg, a bag or a
pocket and come back, each on a control that runs from 0 to 1.

The extra controls, all zero at rest:

    chew   the stranger's silent jaw, written by blocking.base
    gape   his mouth held open under the tossed egg
    ear    Marv's right hand at his earpiece
    bite   the stranger's egg at his mouth
    offer  his bag held out across the aisle
    take   a right hand into the bag (Gus on the bus, the stranger at the curb)
    tuck   Gus's right hand at his breast pocket
    draw   Marv's right hand inside his jacket
    lift   an egg held up: the stranger's to the sun, Gus's in front of his chest
    toss   the dip before the throw
    send   the upward swing through release
    peer   both his hands tipping the empty bag toward his face
    rap    Gus's egg on the dashboard
    peel   Gus's hands together over the egg
    nose   Gus's nostrils
    down   the stranger still on the bus step, one in the doorway to zero on the pavement
"""

from functools import lru_cache
from math import pi, sin

import numpy as np
from cabin import FLOOR, HIP, HUB, RADIUS, TILT
from ensemble import perform
from ensemble.bones import SIDES, axis_angle, frame as basis, slerp
from model import A, Y, mix, norm, rx, ry, rz

import layout
import props

rig = perform.rig
EXTRA = "chew gape ear bite offer take tuck draw lift toss send peer rap peel nose down".split()
SCALE = 0.84  # the figure draws its hands this much smaller about the wrist

KIDS = {}
for _bone in rig.order:
    KIDS.setdefault(rig.bones[_bone]["parent"], []).append(_bone)


def below(bone):
    found, queue = [], list(KIDS.get(bone, []))
    while queue:
        b = queue.pop()
        found.append(b)
        queue.extend(KIDS.get(b, []))
    return found


HAND_BONES = {side: below("wrist." + side) for _, side in SIDES}
FOOT_BONES = {side: below("foot." + side) for _, side in SIDES}
JAW_BONES = below("jaw")


def smooth(x):
    x = min(1.0, max(0.0, float(x)))
    return x * x * (3 - 2 * x)


# Finger shapes: three joint angles for index, middle, ring and little finger, then the thumb.
def _curl(amount):
    return [(k * amount, (k + 15) * amount, 21 * amount) for k in (29, 37, 42, 49)]


# Each shape: finger joints, thumb joints, and how far the thumb swings in under the palm (degrees).
SHAPES = {
    "rest": (_curl(0.3), (-10, 12, 8), 0),
    "loose": (_curl(0.46), (-6, 14, 10), 6),
    "flat": ([(3, 5, 3), (4, 6, 4), (5, 7, 4), (6, 8, 5)], (-12, 8, 4), 0),
    "two": ([(5, 7, 4), (8, 9, 5), (84, 94, 58), (86, 94, 60)], (14, 44, 40), 58),
    "pinch": ([(36, 42, 22), (42, 46, 24), (60, 62, 34), (66, 66, 36)], (4, 22, 18), 34),
    "hold": ([(40, 50, 28), (44, 52, 30), (48, 54, 30), (52, 56, 32)], (-4, 18, 14), 12),
    "cup": ([(24, 30, 18), (27, 32, 19), (30, 34, 20), (34, 36, 22)], (-14, 10, 8), 0),
    "wheel": ([(40, 60, 29), (47, 61, 33), (49, 63, 32), (51, 61, 34)], (-10, 15, 12), 0),
    "lap": ([(10, 15, 9), (13, 17, 12), (16, 19, 13), (18, 21, 15)], (-10, 15, 12), 0),
    "fist": ([(70, 84, 50), (74, 86, 52), (76, 86, 52), (78, 86, 54)], (16, 30, 26), 40),
}
SPREAD = (-2, -1, 1, 2)
POINTS = {"two": (2, 3), "pinch": (1, 2, 3), "index": (2,), "palm": ()}


def spec(wrist, guide, fwd, palm, shape="rest"):
    curl, thumb, oppose = SHAPES[shape]
    return dict(wrist=A(wrist, dtype=float), guide=A(guide, dtype=float), fwd=norm(A(fwd, dtype=float)),
                palm=norm(A(palm, dtype=float)), curl=A(curl, dtype=float), thumb=A(thumb, dtype=float),
                oppose=A(float(oppose)), spread=A((-11, 8, 1, 2) if shape == "two" else SPREAD, dtype=float))


@lru_cache(None)
def _swing(side):
    """Axis and sense that carry the thumb from beside the hand to under the palm, in bind space."""
    s = 1 if side == "L" else -1
    fwd, palm = rig.hand_frame(side, s)
    thumb = norm(rig.head[f"finger1-2.{side}"] - rig.head[f"finger1-1.{side}"])
    out = thumb - (thumb @ fwd) * fwd
    return fwd, 1.0 if np.cross(out, palm) @ fwd > 0 else -1.0


def fingers(world, local, side, arm, t):
    """Orient one hand and shape its fingers from an arm spec."""
    s = 1 if side == "L" else -1
    rig.hand(world, local, side, s, dict(fwd=arm["fwd"], palm=arm["palm"], curl=arm["curl"], spread=arm["spread"],
                                          thumb=arm["thumb"]), t, ripple=False)
    oppose = float(arm["oppose"])
    if oppose:
        axis, sense = _swing(side)
        name = f"finger1-1.{side}"
        local[name] = axis_angle(axis, np.radians(sense * oppose)) @ local[name]


def hand_turn(side, fwd, palm):
    """The wrist's world rotation for a hand pointing along fwd with its palm facing palm."""
    s = 1 if side == "L" else -1
    rest = rig._fingers(side, s, SPREAD)[0]
    fwd = norm(A(fwd, dtype=float))
    palm = A(palm, dtype=float) - (A(palm, dtype=float) @ fwd) * fwd
    return basis(norm(palm), fwd) @ rest


@lru_cache(None)
def reach_of(side, shape, point):
    """From the wrist to a point of the drawn hand, in the hand's own bind frame."""
    s = 1 if side == "L" else -1
    world, local = {"lowerarm01." + side: np.eye(3)}, {}
    fwd, palm = rig.hand_frame(side, s)
    fingers(world, local, side, spec(np.zeros(3), np.zeros(3), fwd, palm, shape), 0.0)
    world.pop("lowerarm02." + side, None)
    R, P = rig.solve(world=world, local=local)
    wrist = P["wrist." + side]
    if point == "palm":
        out = (P[f"finger3-1.{side}"] - wrist) * 0.6
    else:
        out = np.mean([rig.tip(R, P, f"finger{n}-3.{side}") - wrist for n in POINTS[point]], axis=0)
    return world["wrist." + side].T @ out * SCALE


def touching(side, target, guide, fwd, palm, shape, point):
    """An arm whose fingers (`point`) land exactly on `target`."""
    turn = hand_turn(side, fwd, palm)
    return spec(A(target, dtype=float) - turn @ reach_of(side, shape, point), guide, fwd, palm, shape)


def blend(base, *moves):
    """Mix a rest arm with weighted targets. A move is (weight, spec) or (weight, spec, arc):
    the arc is added to the wrist in mid-move so the hand swings round instead of through."""
    weights = [max(0.0, float(m[0])) for m in moves]
    total = sum(weights)
    if total <= 1e-6:
        return dict(base)
    scale = 1 / max(1.0, total)
    rest = 1 - min(1.0, total)
    out = {}
    for name in base:
        out[name] = rest * base[name] + sum(w * scale * m[1][name] for w, m in zip(weights, moves))
    for w, m in zip(weights, moves):
        if len(m) > 2 and 0 < w < 1:
            out["wrist"] = out["wrist"] + A(m[2], dtype=float) * sin(pi * w)
    return out


def repose(p, arms=None, ankles=None, jaw=None):
    """Solve the figure again with new arms, feet or jaw. Everything else stays as it was."""
    world, local = dict(p["R"]), {}
    for side, arm in (arms or {}).items():
        for bone in HAND_BONES[side]:
            world.pop(bone, None)
        rig.reach(world, p["P"], side, arm["wrist"], arm["guide"])
        fingers(world, local, side, arm, p["t"])
    for side, (ankle, toe, pole) in (ankles or {}).items():
        for bone in FOOT_BONES[side]:
            world.pop(bone, None)
        keep = world["root"]
        if pole is not None:
            world["root"] = pole
        rig.plant(world, p["P"], side, A(ankle, dtype=float), toe)
        world["root"] = keep
    if jaw is not None:
        for bone in JAW_BONES:
            world.pop(bone, None)
        world["jaw"] = p["R"]["head"] @ rx(10 * jaw)
        p["talk"] = float(jaw)
    p["R"], p["P"] = rig.solve(world=world, local=local, origin=p["P"]["root"])
    return p


def drawn(p, side, point):
    """Where a point of the hand is drawn, allowing for the smaller hands."""
    return mix(p["P"]["wrist." + side], point, SCALE)


def grip(p, side, fingers=(1, 2, 3)):
    """Between the thumb and the first fingers: where a held egg sits."""
    return np.mean([drawn(p, side, rig.tip(p["R"], p["P"], f"finger{n}-3.{side}")) for n in fingers], axis=0)


def hand_axes(p, side):
    """Unit vectors of the solved hand: along the fingers and out of the palm."""
    s = 1 if side == "L" else -1
    fwd, palm = rig.hand_frame(side, s)
    turn = p["R"]["wrist." + side]
    return turn @ fwd, turn @ palm


def body(c, frame):
    row = np.array([c[name] for name in perform.COLUMNS], dtype=float)
    p = perform.pose(row, frame)
    p["c"] = c
    p["origin"] = p["P"]["root"].copy()
    p["seat"] = ry(c["hips"])
    p["items"] = []
    p["chew"] = p["nose"] = 0.0
    return p


def thigh(p, s, shape="rest", out=0.17, up=0.118, fore=0.25, elbow=0.55):
    """A hand at rest on its own thigh."""
    seat = p["seat"]
    return spec(p["origin"] + seat @ [s * out, up, fore], p["C"] @ [elbow * s, -1.0, -0.6],
                seat @ [-0.30 * s, -0.10, 0.95], seat @ [0.08 * s, -1.0, -0.08], shape)


def hang(p, s, shape="loose"):
    """A hand hanging at the side of a standing man."""
    seat = p["seat"]
    origin = A([p["origin"][0], 0.0, p["origin"][2]])
    return spec(origin + seat @ [s * 0.238, 0.835, 0.045], p["C"] @ [0.55 * s, -1.0, -0.6],
                seat @ [-0.06 * s, -1.0, 0.16], seat @ [-s, 0.0, 0.03], shape)


def at_ear(p):
    """Marv's right hand with two fingertips on his earpiece."""
    head = p["R"]["head"]
    return touching("R", p["H"] + head @ props.EAR, p["C"] @ [-0.75, -1.0, 0.45], head @ [0.20, 0.78, -0.46],
                    head @ [0.84, 0.0, 0.42], "two", "two")


def mouth(p, fore=0.0, drop=0.0):
    head = p["R"]["head"]
    return p["H"] + head @ (A([0.0, -0.0705 - drop, 0.097 + fore]) * 1.055)


# The bus ------------------------------------------------------------------------------------


def bus_bag(c):
    """The stranger's bag on the bus: on his lap, or held out across the aisle."""
    origin, seat = A([c["x"], c["y"], c["z"]]), ry(c["hips"])
    w = smooth(c["offer"])
    lap = origin + seat @ [0.06, 0.098, 0.245]
    out = origin + seat @ [0.455, 0.25, 0.265]
    base = mix(lap, out, w) + A([0, 0.045, 0]) * sin(pi * w)
    return base, seat @ rz(-15 * w) @ rx(-5 * w)


def bag_mouth(base, turn, dip=0.0):
    return base + turn @ [0.0, 0.175 - dip, 0.0]


def bag_hand(p, base, turn, lap=1.0):
    """The left hand that carries the bag: over the back of its rim, fingers inside and thumb outside."""
    point = base + turn @ [0.027, 0.172, -0.043]
    return touching("L", point, p["C"] @ [0.7, -1.0, -0.35], turn @ [-0.1, -1., -0.28], turn @ [0., 0., 1.],
                    "pinch", "pinch")


def on_bus(key, c, p, others):
    arms = {}
    if key == "M":
        arms["L"] = thigh(p, 1)
        w = smooth(c["ear"])
        arms["R"] = blend(thigh(p, -1, out=.14, elbow=-.10), (w, at_ear(p), p["C"] @ [-0.03, 0.0, 0.09]))
        # Tuck the elbow in before the hand drops past Gus's sleeve.
        arms["R"]["guide"][0] = .10 - .85*w**4
        arms["R"]["guide"][2] += .48*sin(pi*w)
    elif key == "G":
        base, turn = bus_bag(others["E"])
        reach = touching("R", bag_mouth(base, turn, 0.009), p["C"] @ [-0.25, -0.42, -1.15],
                         turn @ [-0.89, -1., -0.10], turn @ [1., 0., 0.], "pinch", "pinch")
        pocket = props.chest_point(p, 0.088, -0.118, 0.028) if "coat" in p else p["S"] + p["C"] @ [0.088, -0.118, 0.13]
        tuck = touching("R", pocket, p["C"] @ [-0.85, -0.75, 0.3], p["C"] @ [0.80, -0.42, -0.42],
                        p["C"] @ [0.25, 0.10, -0.96], "pinch", "pinch")
        held = spec(p["origin"] + p["seat"] @ [-0.125, 0.405, 0.275], p["C"] @ [-0.6, -1.0, -0.2],
                    p["seat"] @ [0.24, 0.86, 0.45], p["seat"] @ [0.80, -0.08, -0.59], "pinch")
        arms["L"] = thigh(p, 1, out=.14, elbow=-.03)
        # Carry the egg straight to the pocket without passing through the resting pose.
        lift = float(c["lift"])
        if c["tuck"] and lift:
            lift = 1 - smooth(c["tuck"])
        arms["R"] = blend(thigh(p, -1), (smooth(c["take"]), reach, [0, 0.16, 0.02]),
                          (smooth(c["tuck"]), tuck, p["C"] @ [0.0, 0.0, 0.05]), (lift, held))
        p["pocket"] = pocket
    else:
        base, turn = bus_bag(c)
        arms["L"] = bag_hand(p, base, turn, 1 - smooth(c["offer"]))
        rest = spec(p["origin"] + p["seat"] @ [-0.10, 0.285, 0.275], p["C"] @ [-0.7, -1.0, -0.3],
                    p["seat"] @ [0.42, 0.74, 0.52], p["seat"] @ [0.80, -0.20, -0.56], "pinch")
        head = p["R"]["head"]
        bite = touching("R", mouth(p, 0.028, 0.012), p["C"] @ [-0.7, -1.0, 0.2], head @ [0.28, 0.66, -0.70],
                        head @ [0.55, -0.42, -0.72], "pinch", "pinch")
        arms["R"] = blend(rest, (smooth(c["bite"]), bite, p["C"] @ [-0.03, 0.0, 0.05]))
        p["bag"] = (base, turn)
    return arms


# The curb -----------------------------------------------------------------------------------


def step_down(u):
    """The stranger leaving the bus, u from 0 in the doorway to 1 on the pavement.

    Returns his pelvis and both ankles. The right foot leads; the left follows it down.
    """
    x0, y0, z0 = layout.STEP_FROM
    x1, z1, heading = layout.STAND["E"]
    seat = ry(heading)

    def foot(s, a, b):
        k = smooth((u - a) / (b - a))
        start = A([x0, y0, z0]) + seat @ [s * 0.126, 0, 0.057 - 0.025 * s]
        end = A([x1, 0.0, z1]) + seat @ [s * 0.126, 0, 0.057 - 0.025 * s]
        at = mix(start, end, k)
        at[1] += 0.075 * sin(pi * k) + perform.ANKLE
        return at

    k = smooth((u - 0.08) / 0.84)
    drop = smooth((u - 0.30) / 0.5)
    pelvis = A([mix(x0, x1, k), layout.STAND_Y + y0 * (1 - drop) - 0.035 * sin(pi * k), mix(z0, z1, k)])
    return pelvis, {"R": foot(-1, 0.04, 0.52), "L": foot(1, 0.48, 0.96)}


def curb_bag(c):
    """The stranger's bag at the curb: against his left hip, or tipped up to his face."""
    origin, seat = A([c["x"], c["y"], c["z"]]), ry(c["hips"])
    w = smooth(c["peer"])
    hip = origin + seat @ [0.115, 0.045, 0.185]
    up = origin + seat @ [0.015, 0.30, 0.25]
    return mix(hip, up, w), seat @ ry(-12 * (1 - w)) @ rx(-30 * w)


def on_curb(key, c, p, others):
    arms, seat, chest = {}, p["seat"], p["C"]
    if key == "M":
        inside = spec(p["S"] + chest @ [-0.005, -0.205, 0.118], chest @ [-0.55, -1.0, 0.45], chest @ [0.94, 0.28, -0.2],
                      chest @ [0.05, 0.12, -0.99], "flat")
        arms["L"] = hang(p, 1)
        arms["R"] = blend(hang(p, -1), (smooth(c["draw"]), inside, chest @ [-0.04, 0.0, 0.10]))
    elif key == "G":
        arms["L"], arms["R"] = hang(p, 1), hang(p, -1)
    else:
        base, turn = curb_bag(c)
        w = smooth(c["peer"])
        arms["L"] = bag_hand(p, base, turn, 0.35 * (1 - w))
        rest = hang(p, -1)
        dip = touching("R", bag_mouth(base, turn, 0.009), chest @ [-0.8, -0.8, -0.1], turn @ [-0.82, -1., -0.1],
                       turn @ [1., 0., 0.], "pinch", "pinch")
        high = spec(p["origin"] + seat @ [0.05, 0.86, 0.42], chest @ [-0.8, -0.6, 0.3], seat @ [0.12, 0.93, 0.30],
                    seat @ [0.45, -0.28, -0.85], "pinch")
        low = spec(p["origin"] + seat @ [-0.15, 0.30, 0.30], chest @ [-0.8, -1.0, -0.1], seat @ [0.10, 0.25, 0.96],
                   seat @ [0.05, 0.97, -0.25], "cup")
        send = spec(p["origin"] + seat @ [-0.12, 0.78, 0.36], chest @ [-0.8, -0.8, 0.2], seat @ [0.06, 0.80, 0.60],
                    seat @ [0.0, 0.62, -0.78], "flat")
        side = touching("R", base + turn @ [-0.066, 0.172, 0.0], chest @ [-0.7, -1.0, -0.35], turn @ [0.6, 0.7, 0.2],
                        turn @ [0.7, -0.6, 0.3], "pinch", "pinch")
        arms["R"] = blend(rest, (smooth(c["take"]), dip, seat @ [0.0, 0.16, 0.06]), (smooth(c["lift"]), high),
                          (smooth(c["toss"]), low), (smooth(c["send"]), send), (w, side, seat @ [-0.05, 0.0, 0.08]))
        if c["take"] and c["lift"]:
            # Lift the egg itself along a continuous arc. A linear blend of opposite
            # wrist directions would flip the hand halfway from the bag to the sky.
            u = c["lift"]
            lo = hand_turn("R", dip["fwd"], dip["palm"])
            hi = hand_turn("R", high["fwd"], high["palm"])
            rot = slerp(lo, hi, u)
            fwd, palm = rig.hand_frame("R", -1)
            offset = reach_of("R", "pinch", "pinch")
            target = mix(dip["wrist"] + lo @ offset, high["wrist"] + hi @ offset, u)
            target += sin(pi*u) * (seat @ [-.10, .0, .06])
            arms["R"] = touching("R", target, mix(dip["guide"],high["guide"],u),
                                 rot @ fwd, rot @ palm, "pinch", "pinch")
        p["bag"] = (base, turn)
    return arms


# The coupe ----------------------------------------------------------------------------------

RAP = A([-0.32, 0.963, 0.555])  # Gus's egg grip target compensating for finger offset and reach at the 0.931 m dash


def in_car(key, c, p, steer):
    """Wheel-relative grip and a forward footwell on the live rigs, as in Part 17."""
    driver = key == "M"
    base, chest = p["origin"], p["C"]
    arms, ankles = {}, {}
    for s, side in SIDES:
        outside = (s > 0) == driver
        foot = A([base[0] + s * (0.101 if outside else 0.138), FLOOR + 0.092, 0.534 if outside else 0.586])
        # Pole up, so each knee stays in its own lane even at a shallow shin angle.
        ankles[side] = (foot, ry(s * 4), rx(-90))
        if driver:
            radial = rx(TILT) @ rz(-3 * steer) @ [s * np.cos(0.22), np.sin(0.22), 0]
            point = HUB + RADIUS * radial
            fingers = norm(A([0, 0.29, 1.0]))
            arms[side] = spec(point - fingers * 0.084 + radial * 0.037, [s * 0.39, -1, -0.39], fingers, -radial, "wheel")
        else:
            arms[side] = spec(base + [s * 0.173, 0.304, 0.279], [s * 0.255, -1, -0.39], [-s * 0.31, -0.04, 1], -Y, "lap")
    if driver:
        arms["R"] = blend(arms["R"], (smooth(c["ear"]), at_ear(p), [-0.06, 0.03, -0.05]))
    else:
        pocket = props.chest_point(p, 0.088, -0.118, 0.028) if "coat" in p else p["S"] + chest @ [0.088, -0.118, 0.13]
        fetch = touching("R", pocket, chest @ [-0.85, -0.75, 0.3], chest @ [0.80, -0.42, -0.42],
                         chest @ [0.25, 0.10, -0.96], "pinch", "pinch")
        knock = touching("R", RAP, [-0.5, -1.0, -0.3], [0.10, -0.30, 0.95], [0.05, -0.95, -0.30], "pinch", "pinch")
        w = smooth(c["peel"])
        carry = float(c["lift"]) * (1 - smooth(c["rap"]))
        centre = base + [0.03, 0.50, 0.29]
        held = touching("R", centre + [-0.012, 0.0, 0.0], chest @ [-0.7, -1.0, -0.2], [0.72, 0.30, 0.62],
                        [0.35, 0.55, -0.76], "pinch", "pinch")
        pick = touching("L", centre + [0.03, 0.022 + 0.008 * sin(p["t"] * 7.0), 0.004], chest @ [0.7, -1.0, -0.2],
                        [-0.75, 0.2, 0.62], [-0.3, -0.6, -0.74], "pinch", "index")
        arms["R"] = blend(arms["R"], (smooth(c["tuck"]), fetch, chest @ [0.0, 0.0, 0.05]),
                          (smooth(c["rap"]), knock, [0.0, 0.06, -0.03]), (carry, held))
        arms["L"] = blend(arms["L"], (w, pick))
        p["pocket"] = pocket
    return arms, ankles


def pose(key, c, frame, place, others=None, steer=0.0):
    """One figure for one frame. `others` holds the rows of the rest of the cast."""
    p = body(c, frame)
    jaw = None
    if key == "E":
        jaw = max(float(c["jaw"]), float(c["chew"]), 1.7 * float(c["gape"]))
        p["chew"] = float(c["chew"])
    p["nose"] = float(c["nose"])
    if place == "car":
        arms, ankles = in_car(key, c, p, steer)
        return repose(p, arms, ankles, jaw)
    if place == "bus":
        return repose(p, on_bus(key, c, p, others or {}), None, jaw)
    ankles = None
    if key == "E" and c["down"] > 0:
        _, feet = step_down(1 - float(c["down"]))
        ankles = {side: (at, p["seat"] @ ry((1 if side == "L" else -1) * 9), None) for side, at in feet.items()}
    return repose(p, on_curb(key, c, p, others or {}), ankles, jaw)
