"""The fitted skeleton the V4 man and both Corner men stand on.

Forward kinematics, blend skinning, two-link limbs and hand shapes, moved from the Afterrain
V4 study (`body.py`, `pose.py`, `motion.py`).  The fitted data lives in `media/cast_part15`
and is the study's own: 163 bones of the MakeHuman default skeleton, 139 of them weighted.
Metres, Y up, +Z in front of the face.
"""

from pathlib import Path

import numpy as np

from model import A, cross3, Z, norm, sin

CAST = Path(__file__).resolve().parents[2] / "media/cast_part15"
SIDES = ((1, "L"), (-1, "R"))


def gauss(x):
    return np.exp(-x * x)


def rot_between(a, b):
    """Smallest rotation taking unit vector a onto unit vector b."""
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    v = cross3(a, b)
    c = float(a @ b)
    if c < -0.999999:
        axis = cross3(a, [1, 0, 0])
        if np.linalg.norm(axis) < 1e-6:
            axis = cross3(a, [0, 1, 0])
        axis /= np.linalg.norm(axis)
        return axis_angle(axis, np.pi)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def axis_angle(axis, ang):
    axis = np.asarray(axis, float)
    axis = axis / np.linalg.norm(axis)
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * k + (1 - np.cos(ang)) * k @ k


def frame(x, y):
    """Rotation whose columns are an orthonormal frame with y exact and x as close as possible."""
    y = y / np.linalg.norm(y)
    x = x - (x @ y) * y
    x /= np.linalg.norm(x)
    z = cross3(x, y)
    return np.stack([x, y, z], 1)


def slerp(r0, r1, u):
    """Interpolate two rotation matrices."""
    r = r0.T @ r1
    ang = np.arccos(np.clip((np.trace(r) - 1) / 2, -1, 1))
    if ang < 1e-6:
        return r0.copy()
    axis = np.array([r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]]) / (2 * np.sin(ang))
    return r0 @ axis_angle(axis, ang * u)


def twist_about(Q, axis):
    """Angle of the twist part of rotation Q about a unit axis."""
    w = np.sqrt(max(0.0, 1 + np.trace(Q))) / 2
    if w < 1e-6:
        return np.pi
    v = np.array([Q[2, 1] - Q[1, 2], Q[0, 2] - Q[2, 0], Q[1, 0] - Q[0, 1]]) / (4 * w)
    return 2 * np.arctan2(v @ axis, w)


class Rig:
    """Forward kinematics and blend skinning on the fitted bones."""

    def __init__(self, folder=CAST):
        d = np.load(folder / "skeleton.npz")
        self.order = d["bones"].tolist()
        self.names = d["names"].tolist()
        self.index = {n: i for i, n in enumerate(self.names)}
        self.bones = {n: {"parent": parent or None} for n, parent in zip(self.order, d["parent"].tolist())}
        self.head = dict(zip(self.order, d["heads"]))
        self.tail = dict(zip(self.order, d["tails"]))
        self.offset = {b: self.head[b] - self.head[p] for b, p in zip(self.order, d["parent"].tolist()) if p}
        self.bind = A([self.head[b] for b in self.names])
        # Only hips and shoulders and their ancestors enter the first IK solve.
        roots = set()
        for side in ("L", "R"):
            for name in ("upperleg01", "upperarm01"):
                bone = name + "." + side
                while bone is not None:
                    roots.add(bone)
                    bone = self.bones[bone]["parent"]
        self.limb_roots = [b for b in self.order if b in roots]
        self.mouth = {n: d[n] for n in ("open", "parling", "pursing", "part-later")}
        self.hands = dict(np.load(folder / "hands.npz"))

    def solve(self, world=None, local=None, origin=None, *, roots_only=False):
        """World rotations relative to rest. `world` overrides a bone's absolute
        rotation; `local` composes with the parent's. Returns rotations and heads."""
        world = world or {}
        local = local or {}
        R, P = {}, {}
        for b in (self.limb_roots if roots_only else self.order):
            p = self.bones[b]["parent"]
            if p is None:
                R[b] = world.get(b, local.get(b, np.eye(3)))
                P[b] = self.head[b] if origin is None else np.asarray(origin, float)
                continue
            P[b] = P[p] + R[p] @ self.offset[b]
            if b in world:
                R[b] = world[b]
            elif b in local:
                R[b] = R[p] @ local[b]
            else:
                R[b] = R[p].copy()
        return R, P

    def tip(self, R, P, b):
        return P[b] + R[b] @ (self.tail[b] - self.head[b])

    def matrices(self, R, P):
        rotation = A([R[b] for b in self.names])
        heads = A([P[b] for b in self.names])
        M = np.empty((len(self.names), 3, 4), np.float32)
        M[:, :, :3] = rotation
        M[:, :, 3] = heads - np.matvec(rotation, self.bind)
        return M.reshape(len(self.names), 12)

    def skin(self, R, P, rest, W, *, matrices=None):
        """Linear blend skinning of attached points with their own weight rows."""
        if matrices is None:
            matrices = self.matrices(R, P)
        blend = (W @ matrices).reshape(-1, 3, 4)
        out = np.einsum("nij,nj->ni", blend[:, :, :3], rest) + blend[:, :, 3]
        return out, blend[:, :, :3]

    # Limbs ------------------------------------------------------------------------------

    def plant(self, world, P, side, ankle, toe):
        """Two-bone leg IK with the knee pole in front of the hip."""
        a, b, c = [n + "." + side for n in ("upperleg01", "lowerleg01", "foot")]
        femur, shin = self.head[b] - self.head[a], self.head[c] - self.head[b]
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

    def reach(self, world, P, side, wrist, guide):
        """Exact two-link arm IK to a wrist position, the elbow swung toward `guide`."""
        up, lo, wr = [n + "." + side for n in ("upperarm01", "lowerarm01", "wrist")]
        sh = P[up]
        l1 = np.linalg.norm(self.head[lo] - self.head[up])
        l2 = np.linalg.norm(self.head[wr] - self.head[lo])
        axis = norm(wrist - sh)
        dist = np.clip(np.linalg.norm(wrist - sh), abs(l1 - l2) + 0.001, l1 + l2 - 0.001)
        x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
        guide = A(guide, dtype=float)
        pole = norm(guide - (axis @ guide) * axis)
        E = sh + x * axis + pole * np.sqrt(max(0, l1 * l1 - x * x))
        W = sh + dist * axis
        u, f = norm(E - sh), norm(W - E)
        world[up] = world["upperarm02." + side] = rot_between(self.head[lo] - self.head[up], u)
        world[lo] = world["lowerarm02." + side] = rot_between(self.head[wr] - self.head[lo], f)
        return E, W

    def hand_frame(self, side, s):
        h = self.head
        wr = h[f"wrist.{side}"]
        mid = h[f"finger3-1.{side}"]
        fwd = (mid - wr) / np.linalg.norm(mid - wr)
        across = h[f"finger5-1.{side}"] - h[f"finger2-1.{side}"]
        # The thumb pad lies on the palmar side of the metacarpal plane.
        palm = s * cross3(across, fwd)
        palm -= (palm @ fwd) * fwd
        palm /= np.linalg.norm(palm)
        return fwd, palm

    def hand(self, world, local, side, s, spec, t, ripple=None):
        """Orient the hand and curl the fingers.  `ripple` adds the idle finger motion of the
        study's left hand; by default only the left hand has it, as there."""
        fwd0, palm0 = self.hand_frame(side, s)
        fwd = np.array(spec["fwd"], float)
        fwd /= np.linalg.norm(fwd)
        palm = np.array(spec["palm"], float)
        palm -= (palm @ fwd) * fwd
        palm /= np.linalg.norm(palm)
        Rh = frame(palm, fwd) @ frame(palm0, fwd0).T
        # Let the forearm carry the twist so the wrist only bends.
        lo1, lo2 = f"lowerarm01.{side}", f"lowerarm02.{side}"
        Rf = world[lo1]
        f = Rf @ ((self.head[f"wrist.{side}"] - self.head[lo1]))
        f /= np.linalg.norm(f)
        tw = twist_about(Rh @ Rf.T, f)
        world[lo1] = axis_angle(f, 0.45 * tw) @ Rf
        world[lo2] = axis_angle(f, 0.9 * tw) @ Rf
        world[f"wrist.{side}"] = Rh
        h = self.head
        ripple = (s > 0) if ripple is None else ripple
        for i, fing in enumerate(range(2, 6)):
            bones = [f"finger{fing}-{j}.{side}" for j in (1, 2, 3)]
            d = h[bones[0].replace("-1.", "-2.")] - h[bones[0]]
            d /= np.linalg.norm(d)
            axis = cross3(d, palm0)
            axis /= np.linalg.norm(axis)
            spread = axis_angle(palm0, np.radians(spec["spread"][i] * s))
            flex = spec["curl"][i]
            lift = 0.0
            if ripple:
                # Afterrain's finger ripple (little finger first) and index tap.
                k = 3 - i
                lift = 7 * gauss((t - 2.44 - k * 0.105) / 0.28) + 1.7 * sin(t * 3 + k * 0.8)
                lift += 10 * (k / 3) ** 4 * gauss((t - 4.08) / 0.15)
            local[bones[0]] = spread @ axis_angle(axis, np.radians(flex[0] - lift))
            local[bones[1]] = axis_angle(axis, np.radians(flex[1] - 0.4 * lift))
            local[bones[2]] = axis_angle(axis, np.radians(flex[2]))
        t1 = [f"finger1-{j}.{side}" for j in (1, 2, 3)]
        d = h[t1[1]] - h[t1[0]]
        d /= np.linalg.norm(d)
        axis = cross3(d, palm0)
        axis /= np.linalg.norm(axis)
        for b, ang in zip(t1, spec["thumb"]):
            local[b] = axis_angle(axis, np.radians(ang))
