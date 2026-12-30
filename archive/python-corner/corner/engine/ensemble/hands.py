"""Named hand poses, reach targets and skin constraints for the ensemble rig."""

from functools import lru_cache
from math import pi, sin

import numpy as np
from model import A, mix, norm, rx, ry

from ensemble import perform
from ensemble.bones import SIDES, axis_angle
from ensemble.bones import frame as basis

rig = perform.rig
SCALE = 0.84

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


def _curl(amount):
    return [(k * amount, (k + 15) * amount, 21 * amount) for k in (29, 37, 42, 49)]


SHAPES = {
    "rest": (_curl(0.3), (-10, 12, 8), 0),
    "loose": (_curl(0.46), (-6, 14, 10), 6),
    "flat": ([(3, 5, 3), (4, 6, 4), (5, 7, 4), (6, 8, 5)], (-12, 8, 4), 0),
    "two": ([(5, 7, 4), (8, 9, 5), (84, 94, 58), (86, 94, 60)], (14, 44, 40), 58),
    "pinch": ([(36, 42, 22), (42, 46, 24), (60, 62, 34), (66, 66, 36)], (4, 22, 18), 34),
    "hold": ([(40, 50, 28), (44, 52, 30), (48, 54, 30), (52, 56, 32)], (-4, 18, 14), 12),
    "cup": ([(24, 30, 18), (27, 32, 19), (30, 34, 20), (34, 36, 22)], (-14, 10, 8), 0),
    "type": ([(21, 30, 19), (27, 37, 22), (32, 36, 20), (37, 31, 18)], (-19.34, 4.15, 6.07), 24.1),
    "offer": (
        [(-13.73, 38.48, 41.18), (9.98, 50.3, 37.64), (32.72, 44.41, 31), (59.22, 22.64, 12.47)],
        (-40.21, 25.91, 18.28),
        46.92,
    ),
    "trigger": ([(-15, 5, 6), (47, 61, 33), (49, 63, 32), (51, 61, 34)], (-10, 15, 12), 0),
    "wheel": ([(40, 60, 29), (47, 61, 33), (49, 63, 32), (51, 61, 34)], (-10, 15, 12), 0),
    "lap": ([(10, 15, 9), (13, 17, 12), (16, 19, 13), (18, 21, 15)], (-10, 15, 12), 0),
    "fist": ([(70, 84, 50), (74, 86, 52), (76, 86, 52), (78, 86, 54)], (16, 30, 26), 40),
    "point": ([(4, 6, 4), (78, 92, 56), (82, 94, 58), (84, 94, 60)], (14, 42, 38), 52),
    "slab": ([(1.4, 2.1, 1.26), (1.82, 2.38, 1.68), (2.24, 2.66, 1.82), (2.52, 2.94, 2.1)], (-10, 15, 12), 0),
}
SPREAD = (-2, -1, 1, 2)
POINTS = {"two": (2, 3), "pinch": (1, 2, 3), "index": (2,), "middle": (3,), "fingers": (2, 3, 4), "thumb": (1,), "palm": ()}


def spec(wrist, guide, fwd, palm, shape="rest"):
    curl, thumb, oppose = SHAPES[shape]
    return {
        "wrist": A(wrist, dtype=float),
        "guide": A(guide, dtype=float),
        "fwd": norm(A(fwd, dtype=float)),
        "palm": norm(A(palm, dtype=float)),
        "curl": A(curl, dtype=float),
        "thumb": A(thumb, dtype=float),
        "oppose": A(float(oppose)),
        "spread": A((-11, 8, 1, 2) if shape == "two" else SPREAD, dtype=float),
    }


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
    rig.hand(
        world,
        local,
        side,
        s,
        {
            "fwd": arm["fwd"],
            "palm": arm["palm"],
            "curl": arm["curl"],
            "spread": arm["spread"],
            "thumb": arm["thumb"],
        },
        t,
        ripple=False,
    )
    oppose = float(arm["oppose"])
    if oppose:
        axis, sense = _swing(side)
        name = f"finger1-1.{side}"
        local[name] = axis_angle(axis, np.radians(sense * oppose)) @ local[name]


def hand_turn(side, fwd, palm):
    """The wrist's world rotation for a hand pointing along fwd with its palm facing palm."""
    s = 1 if side == "L" else -1
    bind_fwd, bind_palm = rig.hand_frame(side, s)
    rest = basis(bind_palm, bind_fwd).T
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


@lru_cache(None)
def skin_of(side, shape):
    """The drawn skin of a hand, from its wrist, in the hand's own bind frame."""
    s = 1 if side == "L" else -1
    world, local = {"lowerarm01." + side: np.eye(3)}, {}
    fwd, palm = rig.hand_frame(side, s)
    fingers(world, local, side, spec(np.zeros(3), np.zeros(3), fwd, palm, shape), 0.0)
    world.pop("lowerarm02." + side, None)
    R, P = rig.solve(world=world, local=local)
    skin, _ = rig.skin(R, P, rig.hands[side + "xyz"], rig.hands[side + "weight"], matrices=rig.matrices(R, P))
    return (skin - P["wrist." + side]) @ world["wrist." + side] * SCALE


def flesh(side, shape, fwd, palm, into, round_=False):
    """How far a hand's skin reaches past the middle of its palm toward a surface, in metres.

    A flat surface meets whatever sticks out most, often the fingertips. Something round meets the palm alone.
    """
    way = hand_turn(side, fwd, palm).T @ into
    skin = skin_of(side, shape) - reach_of(side, shape, "palm")
    deep = skin @ way
    if round_:
        deep = deep[np.linalg.norm(skin - deep[:, None] * way, axis=1) < 0.02]
    return float(deep.max())


def touching(side, target, guide, fwd, palm, shape, point):
    """Target the scaled fingertip or group centre. The rig clamps unreachable wrists."""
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
    """Between the thumb and the first fingers: the centre of a grip."""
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


def settled(p, side):
    """The arm that the pose's own row asked for, as a spec to blend from or back to."""
    c = {name: float(p["row"][i]) for name, i in perform.INDEX.items()}
    arm = perform.arm(c, 1 if side == "L" else -1, side, A([c["x"], c["y"], c["z"]]), p["C"])
    return {name: A(value, dtype=float) for name, value in arm.items()} | {"oppose": A(0.0)}


def thigh(p, s, shape="rest", out=0.17, up=0.118, fore=0.25, elbow=0.55):
    """A hand at rest on its own thigh."""
    seat = p["seat"]
    return spec(
        p["origin"] + seat @ [s * out, up, fore],
        p["C"] @ [elbow * s, -1.0, -0.6],
        seat @ [-0.30 * s, -0.10, 0.95],
        seat @ [0.08 * s, -1.0, -0.08],
        shape,
    )


def hang(p, s, shape="loose"):
    """A hand hanging at the side of a standing man."""
    seat = p["seat"]
    origin = A([p["origin"][0], 0.0, p["origin"][2]])
    return spec(
        origin + seat @ [s * 0.238, 0.835, 0.045],
        p["C"] @ [0.55 * s, -1.0, -0.6],
        seat @ [-0.06 * s, -1.0, 0.16],
        seat @ [-s, 0.0, 0.03],
        shape,
    )


@lru_cache(None)
def hand_data(side):
    """Thumb weights and triangle indices for the drawn hand."""
    weights = rig.hands[side + "weight"]
    thumb = np.sum(weights[:, [rig.names.index(f"finger1-{i}.{side}") for i in (1, 2, 3)]], axis=1)
    faces = rig.hands[side + "faces"]
    return thumb, faces


def wrap(q, faces, r):
    """Push a posed skin cross-section q (N x 2) clear of radius r in place."""
    for _ in range(4):
        tri = q[faces]
        direction = norm(tri.mean(1))
        d = r - np.einsum("ij,ikj->ik", direction, tri)
        rows, cols = np.where(d > 0)
        if not len(rows):
            break
        idx = faces[rows, cols]
        push = np.zeros_like(q)
        np.add.at(push, idx, d[rows, cols, None] * direction[rows])
        q += push / np.maximum(1, np.bincount(idx, minlength=len(q)))[:, None]
    return q
