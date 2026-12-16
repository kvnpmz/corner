"""Stella's performance on the MakeHuman skeleton.

The head keeps Afterrain's timing and orientation curves exactly. The torso
leans over the rail, the elbows rest on the cap and the forearms cross, all
solved on the anatomical skeleton so the shoulders follow from the arms.
"""

import numpy as np

from model import A, ease, sin, rx, ry, rz
from body import axis_angle, frame, slerp


def gauss(x):
    return np.exp(-x * x)


def performance(t):
    """Afterrain's curves, unchanged."""
    turn = ease((t - 1.52) / 1.02)
    react = ease((t - 2.64) / 0.91)
    nod = 0.074 * gauss((t - 4.13) / 0.26)
    blink = max(ease((t - b) * 16) - ease((t - b - 0.099) * 9) for b in (1.6, 4.02))
    smile = 0.027 + 0.433 * react + 0.116 * gauss((t - 3.57) / 0.47) - 0.153 * ease((t - 4.3) / 1.1)
    brow = 0.19 + 0.92 * gauss((t - 2.79) / 0.39) + 0.18 * react
    breathe = 0.005 * sin(t * 2.1) + 0.005 * gauss((t - 2.21) / 0.53) - 0.003 * gauss((t - 4.27) / 0.33)
    H = A([0.009 - 0.029 * turn, 0.506 + breathe - 0.007 * turn - 0.1 * nod, -0.049 + 0.022 * turn])
    yaw = 39 - 33 * turn + 1.8 * sin(t * 2) - 3 * ease((t - 4.42) / 1.23)
    pitch = -2 + 4 * turn + nod * 97 + 2 * sin(t * 2.5)
    roll = -6 + 13 * turn - 4 * ease((t - 3.47) / 0.6)
    gaze = (
        -1.0
        - 20 * ease((t - 1.39) / 0.13)
        + (15 + 1.44 * (t - 3)) * turn
        + 2.1 * ease((t - 4.42) / 1.23)
    )
    return dict(
        t=t, turn=turn, react=react, nod=nod, blink=blink, smile=smile, brow=brow,
        breathe=breathe, H=H, yaw=yaw, pitch=pitch, roll=roll, gaze=gaze, look=pitch - 2,
    )


# Pose constants (metres, degrees). Rail cap top is y = 0, spanning z -0.079..0.179.
LEAN = 18.0          # forward lean of the trunk over the rail
CHEST_LEAN = 7.0     # extra curl of the upper spine
CLAV_UP = 2.0        # shoulder elevation from leaning on the elbows
CLAV_FWD = 9.0       # shoulders roll forward with the arms
ELBOW = {+1: A([0.205, 0.042, 0.035]), -1: A([-0.235, 0.064, 0.050])}
WRIST = {+1: A([-0.040, 0.150, 0.095]), -1: A([0.060, 0.058, 0.070])}


def chest_rotation(p):
    turn = p["turn"]
    return ry(19 - 12 * turn) @ rz(-5 + 3 * turn)


def solve(body, p, overrides=None):
    """Bone rotations and heads for one frame."""
    o = overrides or {}
    lean = o.get("lean", LEAN)
    chest_lean = o.get("chest_lean", CHEST_LEAN)
    base = chest_rotation(p)
    world = {}
    # Trunk: most of the lean happens at the hips, the rest curls the upper back.
    hips = base @ rx(lean)
    world["root"] = hips
    spine = ["spine05", "spine04", "spine03", "spine02", "spine01"]
    for i, b in enumerate(spine):
        world[b] = base @ rx(lean + chest_lean * (i + 1) / len(spine))
    chest = world["spine01"]
    # Head: Afterrain's absolute orientation; the neck shares the difference.
    head = ry(p["yaw"]) @ rz(p["roll"]) @ rx(p["pitch"])
    for b, u in [("neck01", 0.30), ("neck02", 0.55), ("neck03", 0.80), ("head", 1.0)]:
        world[b] = slerp(chest, head, u)
    # Shoulder girdle.
    for s, side in [(+1, "L"), (-1, "R")]:
        c = chest @ rz(s * o.get("clav_up", CLAV_UP)) @ ry(-s * o.get("clav_fwd", CLAV_FWD))
        world[f"clavicle.{side}"] = c
        world[f"shoulder01.{side}"] = c
    R, P = body.solve(world=world)
    # Place the eye centre on Afterrain's head path.
    eye = P["head"] + R["head"] @ (-body.head["head"])
    shift = p["H"] - eye
    origin = body.head["root"] + shift
    R, P = body.solve(world=world, origin=origin)
    # Arms: two-bone IK onto the rail, then hands.
    local = {}
    for s, side in [(+1, "L"), (-1, "R")]:
        wrist = o.get("wrist", WRIST)[s]
        if s > 0:
            # Afterrain's draped hand drifts with the turn and lifts a little
            # before the reaction.
            wrist = wrist + A([-0.007 * p["turn"], 0.005 * gauss((p["t"] - 2.38) / 0.28), 0.0])
        arm(body, world, R, P, side, o.get("elbow", ELBOW)[s], wrist, s)
        spec = o.get("hands", HANDS)[s]
        hand(body, world, local, side, s, spec, p)
    R, P = body.solve(world=world, local=local, origin=origin)
    return R, P, world, origin


# Hand placement: finger direction, palm normal (world) and curls (deg) for
# MCP, PIP and DIP joints, index to little. The left hand drapes over the
# right forearm; the right one tucks behind the left elbow.
HANDS = {
    +1: dict(fwd=(-0.76, -0.39, 0.54), palm=(0.22, -0.51, -0.83),
             curl=[(25, 27, 16), (22, 29, 17), (25, 30, 19), (27, 32, 19)],
             spread=(-5, -2, 2, 5), thumb=(-7, 17, 7)),
    -1: dict(fwd=(0.55, 0.05, -0.83), palm=(-0.35, 0.85, -0.05),
             curl=[(30, 55, 30), (34, 58, 30), (38, 60, 32), (42, 62, 34)],
             spread=(-4, 0, 3, 6), thumb=(20, 25, 15)),
}


def twist_about(Q, axis):
    """Angle of the twist part of rotation Q about a unit axis."""
    w = np.sqrt(max(0.0, 1 + np.trace(Q))) / 2
    if w < 1e-6:
        return np.pi
    v = np.array([Q[2, 1] - Q[1, 2], Q[0, 2] - Q[2, 0], Q[1, 0] - Q[0, 1]]) / (4 * w)
    return 2 * np.arctan2(v @ axis, w)


def hand_frame(body, side, s):
    h = body.head
    wr = h[f"wrist.{side}"]
    mid = h[f"finger3-1.{side}"]
    fwd = (mid - wr) / np.linalg.norm(mid - wr)
    across = h[f"finger5-1.{side}"] - h[f"finger2-1.{side}"]
    # The thumb pad lies on the palmar side of the metacarpal plane.
    palm = s * np.cross(across, fwd)
    palm -= (palm @ fwd) * fwd
    palm /= np.linalg.norm(palm)
    return fwd, palm


def hand(body, world, local, side, s, spec, p):
    fwd0, palm0 = hand_frame(body, side, s)
    fwd = np.array(spec["fwd"], float)
    fwd /= np.linalg.norm(fwd)
    palm = np.array(spec["palm"], float)
    palm -= (palm @ fwd) * fwd
    palm /= np.linalg.norm(palm)
    Rh = frame(palm, fwd) @ frame(palm0, fwd0).T
    # Let the forearm carry the twist so the wrist only bends.
    lo1, lo2 = f"lowerarm01.{side}", f"lowerarm02.{side}"
    Rf = world[lo1]
    f = Rf @ ((body.head[f"wrist.{side}"] - body.head[lo1]))
    f /= np.linalg.norm(f)
    tw = twist_about(Rh @ Rf.T, f)
    world[lo1] = axis_angle(f, 0.45 * tw) @ Rf
    world[lo2] = axis_angle(f, 0.9 * tw) @ Rf
    world[f"wrist.{side}"] = Rh
    h = body.head
    for i, (fing, meta) in enumerate(zip(range(2, 6), range(1, 5))):
        bones = [f"finger{fing}-{j}.{side}" for j in (1, 2, 3)]
        d = h[bones[0].replace("-1.", "-2.")] - h[bones[0]]
        d /= np.linalg.norm(d)
        axis = np.cross(d, palm0)
        axis /= np.linalg.norm(axis)
        spread = axis_angle(palm0, np.radians(spec["spread"][i] * s))
        flex = spec["curl"][i]
        lift = 0.0
        if s > 0:
            # Afterrain's finger ripple (little finger first) and index tap.
            k = 3 - i
            t = p["t"]
            lift = 7 * gauss((t - 2.44 - k * 0.105) / 0.28) + 1.7 * sin(t * 3 + k * 0.8)
            lift += 10 * (k / 3) ** 4 * gauss((t - 4.08) / 0.15)
        local[bones[0]] = spread @ axis_angle(axis, np.radians(flex[0] - lift))
        local[bones[1]] = axis_angle(axis, np.radians(flex[1] - 0.4 * lift))
        local[bones[2]] = axis_angle(axis, np.radians(flex[2]))
    t1 = [f"finger1-{j}.{side}" for j in (1, 2, 3)]
    d = h[t1[1]] - h[t1[0]]
    d /= np.linalg.norm(d)
    axis = np.cross(d, palm0)
    axis /= np.linalg.norm(axis)
    for b, ang in zip(t1, spec["thumb"]):
        local[b] = axis_angle(axis, np.radians(ang))


def arm(body, world, R, P, side, elbow, wrist, s):
    up1, up2 = f"upperarm01.{side}", f"upperarm02.{side}"
    lo1, lo2 = f"lowerarm01.{side}", f"lowerarm02.{side}"
    h = body.head
    S = P[up1]
    L1 = np.linalg.norm(h[lo1] - h[up1])
    L2 = np.linalg.norm(h[f"wrist.{side}"] - h[lo1])
    u0 = (h[lo1] - h[up1]) / L1
    f0 = (h[f"wrist.{side}"] - h[lo1]) / L2
    hinge0 = np.cross(u0, f0)
    hinge0 /= np.linalg.norm(hinge0)
    # The elbow sits at the target's height (on the rail) and as close to
    # the target as the upper arm allows, whatever the trunk lean.
    drop = min(S[1] - elbow[1], L1 * 0.999)
    flat = np.array([elbow[0] - S[0], 0.0, elbow[2] - S[2]])
    flat /= np.linalg.norm(flat)
    E = S + flat * np.sqrt(L1 * L1 - drop * drop) - np.array([0.0, drop, 0.0])
    u = (E - S) / L1
    f = wrist - E
    f /= np.linalg.norm(f)
    hinge = np.cross(u, f)
    hinge /= np.linalg.norm(hinge)
    Ru = frame(hinge, u) @ frame(hinge0, u0).T
    Rf = frame(hinge, f) @ frame(hinge0, f0).T
    world[up1] = Ru
    world[up2] = Ru
    world[lo1] = Rf
    world[lo2] = Rf
    world[f"wrist.{side}"] = Rf
    return E, E + L2 * f
