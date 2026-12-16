"""Stella's body: the MakeHuman CC0 base mesh under Afterrain's head.

Afterrain's head (`renzo.npz`) is a cut-out of the MakeHuman base mesh with
copperline's sculpt. Applying the same sculpt to the whole mesh gives the
body that belongs to that head, so the face art, its UVs and expression
targets stay exactly as they were while the neck, shoulders and arms become
anatomical and skinned instead of hand-built tubes.

Units are metres in Afterrain's head space: the eye centre is the origin,
y is up and the face looks along +z (eyes at z = 0.07).
"""

import json
from pathlib import Path

import numpy as np

import mh
from model import data, root

CACHE = root / "build" / "body_rest.npz"
SCALE = 1.055  # Afterrain draws the head at 1.055; the body keeps that ratio.

SCULPT = {
    "macrodetails/caucasian-male-young": 0.82,
    "macrodetails/caucasian-male-old": 0.10,
    "macrodetails/african-male-young": 0.08,
    "macrodetails/universal-male-young-maxmuscle-averageweight": 0.58,
    "head/head-square": 0.55,
    "head/head-age-incr": 0.13,
    "chin/chin-width-incr": 0.64,
    "chin/chin-prominent-incr": 0.5,
    "chin/chin-height-decr": 0.22,
    "nose/nose-hump-incr": 0.24,
    "nose/nose-width2-incr": 0.22,
    "mouth/mouth-scale-horiz-incr": 0.20,
    "mouth/mouth-angles-up": 0.12,
    "nose/nose-point-down": 0.16,
}
for _s in "lr":
    SCULPT.update({f"cheek/{_s}-cheek-bones-incr": 0.4, f"eyes/{_s}-eye-bag-incr": 0.23})

# Body-only adjustments, faded out above the collar so the head is untouched.
BODY = {
    "macrodetails/universal-male-young-averagemuscle-heavy": 0.0,
}


def _build_rest():
    v, vt, fv, ft = mh.load_obj(mh.MH / "3dobjs/base.obj")
    p = v.copy()
    for k, w in SCULPT.items():
        idx, d = mh.target(k)
        p[idx] += w * d
    eye = p[np.unique(np.array(fv["helper-l-eye"]).ravel())]
    o = (eye.min(0) + eye.max(0)) / 2
    head = 0.1 * (p - [0, o[1], o[2] - 0.70])
    body = np.array(fv["body"])
    bt = np.array(ft["body"])
    cut = body[head[body, 1].mean(1) > -0.162]
    ix = np.unique(cut)
    return dict(rest=head, vt=vt, faces=body, ftex=bt, renzo=ix)


def load_rest():
    if CACHE.exists():
        d = np.load(CACHE)
        return {k: d[k] for k in d.files}
    d = _build_rest()
    CACHE.parent.mkdir(exist_ok=True)
    np.savez_compressed(CACHE, **d)
    return d


def rot_between(a, b):
    """Smallest rotation taking unit vector a onto unit vector b."""
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    v = np.cross(a, b)
    c = float(a @ b)
    if c < -0.999999:
        axis = np.cross(a, [1, 0, 0])
        if np.linalg.norm(axis) < 1e-6:
            axis = np.cross(a, [0, 1, 0])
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
    z = np.cross(x, y)
    return np.stack([x, y, z], 1)


def slerp(r0, r1, u):
    """Interpolate two rotation matrices."""
    r = r0.T @ r1
    ang = np.arccos(np.clip((np.trace(r) - 1) / 2, -1, 1))
    if ang < 1e-6:
        return r0.copy()
    axis = np.array([r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]]) / (2 * np.sin(ang))
    return r0 @ axis_angle(axis, ang * u)


class Body:
    def __init__(self):
        d = load_rest()
        self.unscaled = d["rest"]
        self.rest = d["rest"] * SCALE
        self.vt = d["vt"]
        self.faces = d["faces"]
        self.ftex = d["ftex"]
        self.renzo = d["renzo"]
        skel = json.load(open(mh.MH / "rigs/default.mhskel"))
        joints = {k: self.rest[idx].mean(0) for k, idx in skel["joints"].items()}
        self.bones = skel["bones"]
        self.head = {b: joints[x["head"]] for b, x in self.bones.items()}
        self.tail = {b: joints[x["tail"]] for b, x in self.bones.items()}
        order, seen = [], set()

        def visit(b):
            if b in seen:
                return
            p = self.bones[b]["parent"]
            if p:
                visit(p)
            seen.add(b)
            order.append(b)

        for b in self.bones:
            visit(b)
        self.order = order
        weights = json.load(open(mh.MH / "rigs/default_weights.mhw"))["weights"]
        self.names = [b for b in order if weights.get(b)]
        self.index = {b: i for i, b in enumerate(self.names)}
        W = np.zeros((len(self.rest), len(self.names)), np.float32)
        for b in self.names:
            pairs = np.array(weights[b])
            W[pairs[:, 0].astype(int), self.index[b]] = pairs[:, 1]
        total = W.sum(1, keepdims=True)
        free = total[:, 0] < 1e-6
        W[~free] /= total[~free]
        W[free, self.index["root"]] = 1
        self.W = W
        self.used = np.unique(self.faces)

    # Forward kinematics -------------------------------------------------
    def solve(self, world=None, local=None, origin=None):
        """World rotations relative to rest. `world` overrides a bone's absolute
        rotation; `local` composes with the parent's. Returns rotations and heads."""
        world = world or {}
        local = local or {}
        R, P = {}, {}
        for b in self.order:
            p = self.bones[b]["parent"]
            if p is None:
                R[b] = world.get(b, local.get(b, np.eye(3)))
                P[b] = self.head[b] if origin is None else np.asarray(origin, float)
                continue
            P[b] = P[p] + R[p] @ (self.head[b] - self.head[p])
            R[b] = world[b] if b in world else R[p] @ local.get(b, np.eye(3))
        return R, P

    def tip(self, R, P, b):
        return P[b] + R[b] @ (self.tail[b] - self.head[b])

    def matrices(self, R, P):
        M = np.zeros((len(self.names), 3, 4), np.float32)
        for b, i in self.index.items():
            M[i, :, :3] = R[b]
            M[i, :, 3] = P[b] - R[b] @ self.head[b]
        return M.reshape(len(self.names), 12)

    def skin(self, R, P, rest=None, W=None):
        """Linear blend skinning of the whole base mesh, or of attached points
        with their own weight rows."""
        rest = self.rest if rest is None else rest
        W = self.W if W is None else W
        blend = (W @ self.matrices(R, P)).reshape(-1, 3, 4)
        out = np.einsum("nij,nj->ni", blend[:, :, :3], rest) + blend[:, :, 3]
        return out, blend[:, :, :3]

    def attach(self, points, pool, k=4):
        """Skin weights for extra rest-pose points from their nearest body vertices."""
        from scipy.spatial import cKDTree

        tree = cKDTree(self.rest[pool])
        d, i = tree.query(points, k=k)
        w = 1 / (d + 0.004) ** 2
        w /= w.sum(1, keepdims=True)
        return np.einsum("nk,nkb->nb", w, self.W[pool[i]]).astype(np.float32)


def normals(p, quads):
    a, b, c, d = (p[quads[:, i]] for i in range(4))
    fn = np.cross(c - a, d - b)
    n = np.zeros_like(p)
    for i in range(4):
        np.add.at(n, quads[:, i], fn)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


if __name__ == "__main__":
    b = Body()
    print(len(b.rest), len(b.faces), len(b.names), "bones with weights")
    for k in ["root", "spine01", "neck01", "head", "clavicle.L", "upperarm01.L", "lowerarm01.L", "wrist.L"]:
        print(k, np.round(b.head[k], 3))
