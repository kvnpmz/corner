"""cast_rig.py - what the rig's chain really does, measured key by key on cast.py's BONES.

The exporter's fix (joint translations restored, so the chain is the one the skeleton says) puts
every joint's rotation about the BODY's own axes: the parent's rotations carry the child's frame,
so once they are undone a joint turns about the body's x (forward pitch), y (up) and z (side).
The body is put together in the rider's frame (x left, y up, z toward the viewer; FORWARD is -z),
the exporter writes R = Rz(y) Rx(x) Ry(z) for the angles a key gives a joint, and a walk is
written in that frame.  This file is the one place a key becomes joint angles, and the one place
`../archive/corner/early/kit/anim_gate.py` and `kit/cast_export.py` read the kinematics back from - so the gate measures
the clip the exporter hands the engine, not a second opinion about it.

usage: python3 kit/cast_rig.py       (the rig's constants, and where a straight leg lands)
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import BONES  # noqa: E402

NAMES = [b[0] for b in BONES]
PARENT = [None if b[1] is None else NAMES.index(b[1]) for b in BONES]
REST = [np.array(b[2], np.float64) for b in BONES]
H = 1.80
SOLE_Y = -0.08
TOE_Z = -0.118
HEEL_Z = 0.075
BALL_Z = -0.075
ANKLE_Y = 0.02
CROWN = 0.30
HIP_Y = 0.022
CHILDREN = [[j for j in range(len(NAMES)) if PARENT[j] == i] for i in range(len(NAMES))]

def Rz(y):
    a = math.radians(y)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

def Rx(x):
    a = math.radians(x)
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])

def Ry(z):
    a = math.radians(z)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

def body_rot(x=0.0, y=0.0, z=0.0):
    """the body frame's rotation for (x left, y up, z toward the viewer): pitch x, yaw y, roll
    z.  A key's (pitch, yaw, splay) triple reads as (x, y, z) here."""
    return Rz(y) @ Rx(x) @ Ry(z)

def poses(name, a, b, c):
    """a joint's own rotation for a key.  The foot IS the ankle joint: its key is a pitch in
    the body's frame, relative to the shin - the parent's rotation is backed out.  Every other
    joint takes the key straight."""
    if name.startswith("foot."):
        return Rx(a)
    if name == "hips":
        return body_rot(a, b, c)
    return joint_rot(a, b, c, name.split(".")[-1] in ("R", "right"))

def joint_rot(x, y, z, mirror):
    """a joint's local rotation: the pose about the body's x and y (differenced where the
    limb is mirrored), then the outward splay z about the body's own z."""
    s = -1.0 if mirror else 1.0
    return Rz(z) @ Rx(s * x) @ Ry(s * y)

def fk(bones, hip_y=None):
    """{name: (pitch, yaw, splay)} -> every joint's world matrix, rider frame.  `hip_y` puts
    the hips' joint at that height above the ground line: the rest pose has it at REST['hips'],
    which is 0.10 m above the standing height the figures are built with (their soles are at
    y 0); a walk's contact (animate.WALK["hip_contact"]) is measured from the ground."""
    rel = [REST[i] if PARENT[i] is None else REST[i] - REST[PARENT[i]] for i in range(len(NAMES))]
    if hip_y is None:
        hip_y = bones.get("__hip_y")
    if hip_y is not None:
        h = NAMES.index("hips")
        rel[h] = np.array([rel[h][0], rel[h][1] - (REST[h][1] - hip_y), rel[h][2]], np.float64)
    w = [None] * len(NAMES)
    for i in range(len(NAMES)):
        if NAMES[i].startswith("ankle."):
            continue
        M = np.eye(4)
        if NAMES[i] in bones and not NAMES[i].startswith("__"):
            M[:3, :3] = poses(NAMES[i], *bones[NAMES[i]])
        M[:3, 3] = rel[i]
        w[i] = M if PARENT[i] is None else w[PARENT[i]] @ M
    return w

def pt(w, joint, local):
    return (w[NAMES.index(joint)] @ np.asarray(local + (1.0,)))[:3]

def ankle(w, side):
    return pt(w, "foot." + side, (0.0, 0.0, 0.0))

def sole(w, side):
    return pt(w, "foot." + side, (0.0, SOLE_Y, 0.0))

def toe(w, side):
    return pt(w, "foot." + side, (0.0, SOLE_Y, TOE_Z))

def heel(w, side):
    return pt(w, "foot." + side, (0.0, SOLE_Y, HEEL_Z))

def ball(w, side):
    """the ball of the foot, BALL_Z forward of the joint: the point a rolling tread keeps
    still, and the one a walk's stance is judged on."""
    return pt(w, "foot." + side, (0.0, SOLE_Y, BALL_Z))

def knee(w, side):
    return pt(w, "shin." + side, (0.0, 0.0, 0.0))

def sole_pitch(w, side):
    d = w[NAMES.index("foot." + side)][:3, :3] @ np.array([0.0, 1.0, 0.0])
    return math.degrees(math.asin(max(-1.0, min(1.0, d[2]))))

def crown(w):
    return pt(w, "head", (0.0, CROWN, 0.0))[1]

def fwd(p):
    """a rider point's forward coordinate."""
    return -p[2]

def g(*v):
    """a key's angles, whatever their sign, wrapped to (-180, 180]: the exporter writes degrees
    and the engine turns them; 140 and -220 are the same turn."""
    return tuple(((a + 180.0) % 360.0) - 180.0 for a in v)

def leg_len():
    lt = REST[NAMES.index("thigh.L")][1] - REST[NAMES.index("shin.L")][1]
    ls = REST[NAMES.index("shin.L")][1] - REST[NAMES.index("foot.L")][1]
    return lt, ls

def main():
    lt, ls = leg_len()
    print("cast_rig: %d joints; thigh %.3f m, shin %.3f m; hips %.3f m at rest + %.3f = %.3f"
          % (len(NAMES), lt, ls, REST[NAMES.index("hips")][1], HIP_Y,
             REST[NAMES.index("hips")][1] + HIP_Y))
    for th in (0.0, 10.0, 20.0):
        w = fk({"thigh.L": (th, 0.0, 0.0), "thigh.R": (th, 0.0, 0.0)})
        print("thigh %+.0f -> knee L fwd %+.3f  R fwd %+.3f (the rig keeps the body's frame)"
              % (th, fwd(knee(w, "L")), fwd(knee(w, "R"))))
    for kn in (10.0, -10.0):
        w = fk({"shin.L": (kn, 0.0, 0.0)})
        print("shin +%.0f -> ankle L fwd %+.3f" % (kn, fwd(ankle(w, "L"))))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
