"""Stella's two performances. Distances in metres, Y up, +Z toward the bow."""

import numpy as np

import pose
from body import Body, rot_between, slerp
from model import A, Z, cos, data, ease, mix, norm, pi, rx, ry, rz, sin

SIDES = ((1, "L"), (-1, "R"))
SIT = 6.05
END = 12.5
STEP = 0.55
CUT = 3.2
MUG = A([0.475, 0.766, 0.23])


class StageRig(Body):
    """Sunbreak FK and blend skinning with just the fitted bones used at runtime."""

    def __init__(self):
        d = np.load(data / "skeleton.npz")
        self.order = d["bones"].tolist()
        self.names = d["names"].tolist()
        self.index = {n: i for i, n in enumerate(self.names)}
        self.bones = {
            n: {"parent": parent or None} for n, parent in zip(self.order, d["parent"].tolist())
        }
        self.head = dict(zip(self.order, d["heads"]))
        self.tail = dict(zip(self.order, d["tails"]))
        self.mouth = {n: d[n] for n in ("open", "parling", "pursing", "part-later")}
        self.hands = dict(np.load(data / "hands.npz"))


rig = StageRig()


def smooth(t, begin, end):
    return ease((t - begin) / (end - begin))


def bump(t, centre, width):
    return pose.gauss((t - centre) / width)


def plant(world, P, side, ankle, toe):
    """Two-bone leg IK with the knee pole in front of the hip."""
    a, b, c = [n + "." + side for n in ("upperleg01", "lowerleg01", "foot")]
    femur, shin = rig.head[b] - rig.head[a], rig.head[c] - rig.head[b]
    h = P[a]
    line = ankle - h
    d = np.linalg.norm(line)
    x = (femur @ femur - shin @ shin + d * d) / (2 * d)
    forward = world["root"] @ Z
    pole = norm(forward - norm(line) * (forward @ norm(line)))
    knee = h + x * norm(line) + np.sqrt(max(0, femur @ femur - x * x)) * pole
    world[a] = world["upperleg02." + side] = rot_between(femur, knee - h)
    world[b] = world["lowerleg02." + side] = rot_between(shin, ankle - knee)
    world[c] = toe


def stride(t, side):
    # The foot stays still between heel strike and the following toe-off.
    phase = t / STEP
    s = 1 if side == "L" else -1
    step = int(np.floor((phase - (s < 0)) / 2)) * 2 + (s < 0)
    u = float(np.clip((phase - step - 0.008) / 0.984, 0, 1))
    z = 0.515 * (step - 0.5 + 2 * ease(u) - 5)
    lift = sin(pi * u) ** 2
    toe = ry(5 * s) @ rx(lift * (21 - 38 * u))
    ankle = A([s * (0.099 + 0.019 * lift), 0.092 + 0.082 * lift, z])
    return ankle, toe


def mug(t):
    return MUG + smooth(t, 9.33, 10.22) * A([0.041, 0, 0.197])


def ferry(t):
    p = pose.performance(t)
    R, P, world, origin = pose.solve(rig, p)
    C = R["spine01"] @ rx(-pose.LEAN - pose.CHEST_LEAN)
    # The flat rail fixes the garment landmarks at the V3 marks. Distribute
    # the small fit offsets down each arm, retaining the posed wrist twist.
    u = p["turn"]
    S = A([-0.037 + 0.011 * u, 0.278 + p["breathe"], -0.167 + 0.021 * u])
    for s, side in SIDES:
        up, lo, wr = [n + "." + side for n in ("upperarm01", "lowerarm01", "wrist")]
        sh = S + C @ [0.186 * s, -0.022, -0.01]
        elbow = A([0.195, 0.054, 0.044] if s > 0 else [-0.245, 0.063, 0.055])
        wrist = A(
            [-0.05 - 0.007 * u, 0.171 + 0.005 * bump(t, 2.38, 0.28), 0.098]
            if s > 0
            else [0.069, 0.056, 0.056]
        )
        for a, b, q, r in [(up, lo, sh, elbow), (lo, wr, elbow, wrist)]:
            link = a.replace("01", "02")
            align = rot_between(P[b] - P[a], r - q)
            P[link] = q + align @ (P[link] - P[a]) * np.linalg.norm(r - q) / np.linalg.norm(
                P[b] - P[a]
            )
            R[a], R[link] = align @ R[a], align @ R[link]
        delta = wrist - P[wr]
        for name in rig.order:
            if name.endswith("." + side) and name.startswith(("wrist", "metacarpal", "finger")):
                P[name] += delta
        P[up], P[lo] = sh, elbow
        hip = P["upperleg01." + side]
        plant(world, P, side, hip + [0, -0.875, -0.17], ry(s * 8))
    # Solve the legs out of the pitched pelvis without inheriting the lean.
    r, q = rig.solve(world=world, origin=origin)
    for name in rig.order:
        if name.startswith(("upperleg", "lowerleg", "foot", "toe")):
            R[name], P[name] = r[name], q[name]
    return dict(
        p,
        R=R,
        P=P,
        C=C,
        S=S,
        H=P["head"] - R["head"] @ rig.head["head"],
        rail=True,
        sit=0.0,
        talk=0.0,
        round=0.0,
        wide=0.0,
    )


def arm(world, local, P, s, side, t, walking, phase, reach, gesture):
    up, lo, wr = [n + "." + side for n in ("upperarm01", "lowerarm01", "wrist")]
    sh = P[up]
    l1 = np.linalg.norm(rig.head[lo] - rig.head[up])
    l2 = np.linalg.norm(rig.head[wr] - rig.head[lo])
    wave = s * cos(pi * phase) if walking else 0
    swing = 0.292 * wave
    # Relaxed arm, with a little independent lag below the elbow.
    u = norm(A([0.206 * s, -1, swing - 0.104 + 0.042 * sin(t * 3)]))
    f = norm(A([-0.043 * s, -1, swing + 0.21 + 0.085 * wave]))
    E = sh + l1 * u
    W = E + l2 * f
    finger = norm(f + [0.012 * s, 0, 0.014])
    palm = norm(A([-0.94 * s, -0.05, -0.27]))
    curl = 0.46 + 0.08 * sin(t * 3 + s)
    if not walking:
        # Draw the elbow back before sitting and let the hands settle on
        # the near knee and the edge of the table.
        prep = smooth(t, 5.81, 6.69)
        settle = smooth(t, 6.63, 7.63)
        if s > 0:
            rest = A([0.364, 0.84, 0.025])
            point = mug(t) + [-0.093, 0.079, -0.19]
            dest = mix(rest, point, reach)
            dest[1] += 0.066 * (1 - reach) * reach * 4
            waiting = A([0.282, 1.022, 0.234])
            idle = mix(W, waiting, prep)
            idle[1] += 0.044 * gesture
            W = mix(idle, dest, settle)
            W = mix(W, [0.385, 1.306, 0.44], gesture)
            W[1] += 0.035 * sin(pi * settle)
            finger = norm(
                mix(
                    mix(finger, [0.69, -0.20, 0.7], gesture),
                    mix([0.38, -0.16, 0.94], [0.64, -0.08, 0.77], reach),
                    prep,
                )
            )
            palm = norm(
                mix(
                    mix(palm, [-0.3, 0.91, 0.2], gesture),
                    mix([-0.13, -1, -0.1], [0.12, -0.91, 0.36], reach),
                    prep,
                )
            )
            curl = mix(curl, 0.09, max(prep, gesture))
        else:
            waiting = A([-0.254, 1.016, 0.356])
            W = mix(mix(W, waiting, prep), [-0.177, 0.728, 0.007], settle)
            W[1] += 0.053 * sin(pi * settle)
            finger = norm(mix(finger, [0.35, -0.32, 0.93], prep))
            palm = norm(mix(palm, [0.33, -0.91, -0.17], prep))
            curl = mix(curl, 0.16, prep)
        # Exact two-link IK, elbows trailing the hand at the table.
        axis = norm(W - sh)
        dist = np.clip(np.linalg.norm(W - sh), abs(l1 - l2) + 0.001, l1 + l2 - 0.001)
        x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
        guide = mix([0.61 * s, -0.55, -1], [0.55 * s, -1, -0.6], settle)
        pole = norm(guide - (axis @ guide) * axis)
        E = sh + x * axis + pole * np.sqrt(max(0, l1 * l1 - x * x))
        W = sh + dist * axis
        u, f = norm(E - sh), norm(W - E)
    world[up] = world["upperarm02." + side] = rot_between(rig.head[lo] - rig.head[up], u)
    world[lo] = world["lowerarm02." + side] = rot_between(rig.head[wr] - rig.head[lo], f)
    spec = {
        "fwd": finger,
        "palm": palm,
        "curl": [(c * curl, (c + 15) * curl, 21 * curl) for c in (29, 37, 42, 49)],
        "spread": (-2, -1, 1, 2),
        "thumb": (-10, 12, 8),
    }
    pose.hand(rig, world, local, side, s, spec, {"t": t + 15})


def cabin(t, speech):
    walking = t < CUT
    phase = t / STEP
    gait = sin(pi * phase) if walking else 0.0
    sway = cos(pi * phase) if walking else 0.0
    sit = smooth(t, SIT, 7.57)
    dip = bump(t, 6.87, 0.47)
    reach = smooth(t, 8.48, 9.33) - smooth(t, 10.24, 11.06)
    offer = smooth(t, 9.30, 10.23) - smooth(t, 10.23, 11.37)
    gesture = smooth(t, 4.52, 5.21) - smooth(t, 5.35, 6.14)
    down = smooth(t, 5.72, 6.45) - smooth(t, 7.06, 7.89)
    glance = smooth(t, 8.03, 8.72) - smooth(t, 9.5, 10.19)
    nod = bump(t, 3.98, 0.20) + 0.94 * bump(t, 11.3, 0.23)
    breath = sin(t * 2.85)
    if walking:
        origin = A([-0.038 * gait, 0.942 + 0.043 * gait * gait, 0.515 * (phase - 5) - 0.056])
        lean, yaw, roll = 4 + 1.5 * gait * gait, 5 * sway, -2 * gait
        hips = ry(-5 * sway) @ rz(2 * gait)
        head = ry(-17 + 14 * smooth(t, 0.72, 2.15) - 2 * sway) @ rz(-3 + gait) @ rx(3 + 1.3 * gait)
    else:
        origin = A(
            [
                0.013 * breath + 0.049 * reach,
                0.979 - 0.425 * sit - 0.011 * bump(t, 7.53, 0.1),
                -0.053 - 0.34 * sit + 0.023 * reach,
            ]
        )
        lean = 3 + 23 * dip + 4 * sit + 6 * offer + 0.66 * breath
        yaw = -6 + 8 * gesture + 4 * down + 9 * glance + 6 * offer
        roll = -2 + 2 * sit - 3 * reach + 0.69 * breath
        hips = ry(0.37 * yaw) @ rx(5 * dip)
        head = (
            ry(
                -9
                + 8 * smooth(t, 3.27, 3.9)
                + 3 * gesture
                + 14 * down
                + 28 * glance
                + 6 * smooth(t, 9.51, 10.56)
            )
            @ rz(-4 + 7 * gesture + 3 * sit - 3 * reach + 1.2 * breath)
            @ rx(-2 + 5 * nod + 20 * down + 23 * glance + 3 * sit + 1.8 * breath)
        )
    chest = ry(yaw) @ rz(roll) @ rx(lean)
    world, local = {"root": hips}, {}
    for j in range(5):
        world["spine0" + str(5 - j)] = slerp(hips, chest, (j + 1) / 5)
    for bone, k in [("neck01", 0.3), ("neck02", 0.58), ("neck03", 0.84), ("head", 1)]:
        world[bone] = slerp(chest, head, k)
    for s, side in SIDES:
        lift = 1.6 * gesture + 3 * reach if s > 0 else 0.0
        fwd = 8 * reach + 5 * offer if s > 0 else 0.0
        rot = chest @ rz(s * lift) @ ry(-s * (fwd + 3 * s * sway))
        world["clavicle." + side] = world["shoulder01." + side] = rot
    _, P = rig.solve(world=world, origin=origin)
    for s, side in SIDES:
        if walking:
            ankle, toe = stride(t, side)
        else:
            ankle, toe = A([s * 0.139, 0.092, 0.057 - 0.035 * s]), ry(s * 9)
        plant(world, P, side, ankle, toe)
        arm(world, local, P, s, side, t, walking, phase, reach, gesture)
    talk, rounding, wide = speech[min(round(t * 30), len(speech) - 1)]
    world["jaw"] = head @ rx(10 * talk)
    R, P = rig.solve(world=world, local=local, origin=origin)
    H = P["head"] - R["head"] @ rig.head["head"]
    S = P["spine01"] + chest @ [0, 0.133, 0.008]
    blink = max(
        smooth(t, b, b + 0.06) - smooth(t, b + 0.089, b + 0.197)
        for b in (1.25, 3.32, 5.87, 7.43, 8.14, 9.72, 11.65)
    )
    smile = (
        0.116
        + 0.31 * smooth(t, 1.64, 3.24)
        + 0.07 * gesture
        - 0.29 * down
        - 0.19 * glance
        + 0.13 * bump(t, 11.87, 0.49)
    )
    brow = 0.25 + 0.67 * bump(t, 3.71, 0.41) + 0.5 * gesture + 0.72 * bump(t, 10.92, 0.47)
    gaze = -3 + 12 * glance + 6 * down + 1.15 * sin(3.05 * t) + 6 * smooth(t, 9.40, 9.56)
    return {
        "t": t,
        "R": R,
        "P": P,
        "S": S,
        "C": chest,
        "H": H,
        "turn": 0.93,
        "rail": False,
        "sit": sit,
        "blink": blink,
        "smile": smile,
        "brow": brow,
        "gaze": gaze,
        "look": -3 - 9 * glance - 8 * down,
        "talk": talk,
        "round": rounding,
        "wide": wide,
    }
