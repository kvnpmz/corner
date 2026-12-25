"""A standing or seated performance for the Corner cast: one animation row in, one figure pose out.

Rows follow the series layout and then carry what these bodies add.  All of it is world space:

    x y z            anchor: the pelvis root, metres
    bx by bz         chest, XYZ Euler degrees (lean forward, turn, roll)
    pitch yaw roll   head, XYZ Euler degrees (nod down, turn, tilt)
    jaw fric round wide smile blink brow gazeX gazeY     face channels
    seat             1 seated
    hips             pelvis turn, degrees
    lx ly lz, rx ry rz       wrist targets
    lopen ropen      0 hand resting palm down, 1 hand opened toward the other man
    lcurl rcurl      finger curl, 0 flat to 1 closed
    walk step        shoe lift phase and stride offset

The solve is the study's seated pose (`motion.cabin`): spine eased from pelvis to chest, neck
eased from chest to head, planted feet and exact two-link arms.
"""

import numpy as np

from model import A, mix, norm, rx, ry, rz
from ensemble.bones import SIDES, slerp
from ensemble.figure import rig

COLUMNS = (
    "x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY seat hips "
    "lx ly lz rx ry rz lopen ropen lcurl rcurl walk step cradle load"
).split()
INDEX = {name: i for i, name in enumerate(COLUMNS)}
ROOT = 0.554
ANKLE = 0.092
SPINE = A([0.2, 0.4, 0.6, 0.8, 1.0])
NECK = A([0.3, 0.58, 0.84, 1.0])


def rot(x=0.0, y=0.0, z=0.0):
    """XYZ Euler degrees, the series convention."""
    return rz(z) @ ry(y) @ rx(x)


def row(**values):
    """A row from named channels; anything not named is at rest."""
    r = np.zeros(len(COLUMNS))
    r[INDEX["seat"]] = 1.0
    r[INDEX["lcurl"]] = r[INDEX["rcurl"]] = 0.3
    for name, value in values.items():
        r[INDEX[name]] = value
    return r


def turned(x, y, z):
    """`rot` for whole tracks: one matrix for each frame."""
    (sx, sy, sz), (cx, cy, cz) = (f(np.radians([x, y, z])) for f in (np.sin, np.cos))
    return np.moveaxis(
        A([[cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx],
           [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx],
           [-sy, cy * sx, cy * cx]]), -1, 0)


def angles(R, near):
    """The pitch, yaw and roll columns of head matrices, on the branch closest to `near`."""
    yaw = np.arcsin(np.clip(-R[:, 2, 0], -1, 1))
    one = np.degrees(np.stack([np.arctan2(R[:, 2, 1], R[:, 2, 2]), yaw, np.arctan2(R[:, 1, 0], R[:, 0, 0])], 1))
    two = one * [1, -1, 1] + 180
    one, two = (near + (v - near + 180) % 360 - 180 for v in (one, two))
    first = abs(one - near).sum(1) <= abs(two - near).sum(1)
    return np.where(first[:, None], one, two)


def heads(track):
    """Head origin H and rotation of every row at once, the same as `pose` gives one at a time."""
    at, spin = _spine(track)
    return at["head"] - spin @ rig.head["head"], spin


def shoulders(track, side):
    """The shoulder joint of every row at once, where that arm hangs from."""
    at, _ = _spine(track)
    chest = turned(*(track[:, INDEX[name]] for name in ("bx", "by", "bz")))
    return at["spine01"] + chest @ sum(rig.offset[f"{name}.{side}"] for name in ("clavicle", "shoulder01", "upperarm01"))


def _spine(track):
    """Every joint from the pelvis to the head for whole tracks, and the head's rotation."""
    c = {name: track[:, i] for name, i in INDEX.items()}
    none = np.zeros(len(track))
    spin = [turned(none, c["hips"], none)]
    at, joints = np.stack([c["x"], c["y"], c["z"]], 1), {}
    for goal, steps, names in (
        (turned(c["bx"], c["by"], c["bz"]), SPINE, ("spine05", "spine04", "spine03", "spine02", "spine01")),
        (turned(c["pitch"], c["yaw"], c["roll"]), NECK, ("neck01", "neck02", "neck03", "head")),
    ):
        first = spin[-1]
        step = np.swapaxes(first, 1, 2) @ goal
        angle = np.arccos(np.clip((np.trace(step, axis1=1, axis2=2) - 1) / 2, -1, 1))
        axis = np.stack([step[:, 2, 1] - step[:, 1, 2], step[:, 0, 2] - step[:, 2, 0],
                         step[:, 1, 0] - step[:, 0, 1]], 1) / (2 * np.maximum(np.sin(angle), 1e-9))[:, None]
        x, y, z = axis.T
        skew = np.moveaxis(A([[none, -z, y], [z, none, -x], [-y, x, none]]), -1, 0)
        for u, name in zip(steps, names, strict=True):
            at = joints[name] = at + spin[-1] @ rig.offset[name]
            part = (angle * u)[:, None, None]
            spin.append(first @ (np.eye(3) + np.sin(part) * skew + (1 - np.cos(part)) * skew @ skew))
    return joints, spin[-1]


def arm(c, s, side, origin, chest):
    """The arm and hand a row asks for: wrist, elbow direction, hand axes and fingers."""
    opened, curl = c[side.lower() + "open"], c[side.lower() + "curl"]
    wrist = A([c[side.lower() + axis] for axis in "xyz"])
    guide = mix([0.55 * s, -1.0, -0.6], [0.48 * s, -1.0, 0.18], opened * (1 - c["seat"]))
    finger = norm(mix(chest @ [-0.30 * s, -0.10, 0.95], chest @ [-0.42 * s, 0.50, 0.76], opened))
    palm = norm(mix(chest @ [0.08 * s, -1.0, -0.08], chest @ [-0.80 * s, 0.42, -0.30], opened))
    if not c["seat"]:
        reach = min(1.0, max(0.0, (wrist[2] - origin[2] - 0.125) * 4.5))
        finger = norm(mix([-0.08 * s, -1, 0.18], [-0.25 * s, -0.25, 1.0], reach))
        palm = norm(mix([-s, 0, 0.03], [-0.17 * s, -1.0, -0.12], reach))
        if opened:
            finger = norm(mix(finger, [-0.23 * s, 0.92, -0.22], opened))
            palm = norm(mix(palm, [-s, 0, -0.12], opened))
    if c["cradle"]:
        finger = norm(mix(finger, [0.69, -0.55, -0.184] if s < 0 else [0.6, -0.65, 0.42], c["cradle"]))
    if c["load"]:
        finger = norm(mix(finger, [-s, 0.43, 0.41] if s < 0 else [-0.32, 0.06, 1.0], c["load"]))
        palm = norm(mix(palm, [0, 1, -0.1], c["load"]))
    return {
        "wrist": wrist,
        "guide": mix(chest @ guide, [-0.25, 0.12, -1], c["cradle"] * (s > 0)),
        "fwd": finger,
        "palm": palm,
        "curl": [(k * curl, (k + 15) * curl, 21 * curl) for k in (29, 37, 42, 49)],
        "spread": (-2, -1, 1, 2),
        "thumb": (-10, 12, 8),
    }


def pose(r, frame):
    c = {name: float(r[i]) for name, i in INDEX.items()}
    t = frame / 30
    origin = A([c["x"], c["y"], c["z"]])
    seat = ry(c["hips"])
    chest = rot(c["bx"], c["by"], c["bz"])
    head = rot(c["pitch"], c["yaw"], c["roll"])
    world, local = {"root": seat}, {}
    world.update(
        zip(("spine05", "spine04", "spine03", "spine02", "spine01"), slerp(seat, chest, SPINE), strict=True)
    )
    world.update(zip(("neck01", "neck02", "neck03", "head"), slerp(chest, head, NECK), strict=True))
    for s, side in SIDES:
        world["clavicle." + side] = world["shoulder01." + side] = chest
    _, P = rig.solve(world=world, origin=origin, roots_only=True)
    for s, side in SIDES:
        ankle = origin + seat @ [s * 0.139, 0, 0.45 - 0.035 * s]
        if not c["seat"]:
            ankle = seat @ [s * 0.126, 0, 0.057 - 0.025 * s] + [c["x"], 0, 0]
            if "walk" in INDEX:
                ankle[1] = max(0.0, s * c["walk"]) * 0.08
                ankle += seat @ [0.0, 0.0, s * c["step"]] + [0, 0, c["z"]]
                ankle = mix(
                    ankle,
                    origin + seat @ [s * 0.096, -0.341, 0.465 + 0.035 * s + 0.02 * np.sin(6 * t)],
                    c["cradle"],
                )
        ankle[1] = ANKLE + (ankle[1] if not c["seat"] else 0)
        rig.plant(world, P, side, ankle, seat @ ry(s * 9))
        bent = arm(c, s, side, origin, chest)
        rig.reach(world, P, side, bent["wrist"], bent["guide"])
        rig.hand(world, local, side, s, bent, t, ripple=False)
    talk = c["jaw"] * (1 - 0.35 * c["fric"])
    if c["jaw"] == 0 and not c["seat"] and c["round"] > 0:
        talk = 0.82 * c["round"]
        c["round"] *= 2.0
    world["jaw"] = head @ rx(10 * talk)
    R, P = rig.solve(world=world, local=local, origin=origin)
    return {
        "t": t,
        "frame": frame,
        "row": r,
        "R": R,
        "P": P,
        "S": P["spine01"] + chest @ [0, 0.133, 0.008],
        "C": chest,
        "H": P["head"] - R["head"] @ rig.head["head"],
        "turn": 0.93,
        "rail": False,
        "sit": c["seat"],
        "blink": c["blink"],
        "smile": c["smile"],
        "brow": c["brow"],
        "gaze": c["gazeX"],
        "look": c["gazeY"],
        "talk": talk,
        "round": c["round"],
        "wide": c["wide"],
    }
