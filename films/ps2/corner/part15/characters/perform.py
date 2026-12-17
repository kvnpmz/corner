"""A seated performance for the Corner men: one animation row in, one figure pose out.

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

The solve is the study's seated pose (`motion.cabin`): spine eased from pelvis to chest, neck
eased from chest to head, planted feet and exact two-link arms.
"""

import numpy as np

from model import A, mix, norm, rx, ry, rz
from characters.bones import SIDES, slerp
from characters.figure import rig

COLUMNS = (
    "x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY seat hips "
    "lx ly lz rx ry rz lopen ropen lcurl rcurl"
).split()
INDEX = {name: i for i, name in enumerate(COLUMNS)}
ROOT = 0.554        # pelvis root above the floor on a 0.463 m seat, as the study sits
ANKLE = 0.092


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


def pose(r, frame):
    c = {name: float(r[i]) for name, i in INDEX.items()}
    t = frame / 30
    origin = A([c["x"], c["y"], c["z"]])
    seat = ry(c["hips"])
    chest = rot(c["bx"], c["by"], c["bz"])
    head = rot(c["pitch"], c["yaw"], c["roll"])
    world, local = {"root": seat}, {}
    for j in range(5):
        world["spine0" + str(5 - j)] = slerp(seat, chest, (j + 1) / 5)
    for bone, k in [("neck01", 0.3), ("neck02", 0.58), ("neck03", 0.84), ("head", 1)]:
        world[bone] = slerp(chest, head, k)
    for s, side in SIDES:
        world["clavicle." + side] = world["shoulder01." + side] = chest
    _, P = rig.solve(world=world, origin=origin, roots_only=True)
    for s, side in SIDES:
        ankle = origin + seat @ [s * 0.139, 0, 0.45 - 0.035 * s]
        ankle[1] = ANKLE
        rig.plant(world, P, side, ankle, seat @ ry(s * 9))
        wrist = A([c[side.lower() + axis] for axis in "xyz"])
        rig.reach(world, P, side, wrist, chest @ [0.55 * s, -1, -0.6])
        opened, curl = c[side.lower() + "open"], c[side.lower() + "curl"]
        finger = norm(mix(chest @ [-0.30 * s, -0.10, 0.95], chest @ [-0.42 * s, 0.50, 0.76], opened))
        palm = norm(mix(chest @ [0.08 * s, -1.0, -0.08], chest @ [-0.80 * s, 0.42, -0.30], opened))
        spec = {
            "fwd": finger,
            "palm": palm,
            "curl": [(k * curl, (k + 15) * curl, 21 * curl) for k in (29, 37, 42, 49)],
            "spread": (-2, -1, 1, 2),
            "thumb": (-10, 12, 8),
        }
        rig.hand(world, local, side, s, spec, t, ripple=False)
    talk = c["jaw"] * (1 - 0.35 * c["fric"])
    world["jaw"] = head @ rx(10 * talk)
    R, P = rig.solve(world=world, local=local, origin=origin)
    return {
        "t": t, "frame": frame, "row": r,
        "R": R, "P": P,
        "S": P["spine01"] + chest @ [0, 0.133, 0.008],
        "C": chest,
        "H": P["head"] - R["head"] @ rig.head["head"],
        "turn": 0.93, "rail": False, "sit": c["seat"],
        "blink": c["blink"], "smile": c["smile"], "brow": c["brow"],
        "gaze": c["gazeX"], "look": c["gazeY"],
        "talk": talk, "round": c["round"], "wide": c["wide"],
    }
