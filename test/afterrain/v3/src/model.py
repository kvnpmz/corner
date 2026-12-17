"""Small Y-up mesh builder. Metres, right-handed; +Z is the front of a face."""

from collections import defaultdict
from contextlib import contextmanager
from math import cos, pi, sin
from math import radians as rad
from pathlib import Path

import numpy as np

A = np.asarray
X, Y, Z = np.eye(3)
O = np.zeros(3)
Rng = np.random.default_rng
root = Path(__file__).resolve().parents[1]
data = root / "data"


def norm(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1.0e-12)


def rx(a):
    c, s = cos(rad(a)), sin(rad(a))
    return A([[1.0, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    return np.roll(rx(a), (1, 1), axis=(0, 1))


def rz(a):
    return np.roll(rx(a), (2, 2), axis=(0, 1))


def align(y, ref=Z):
    y = norm(y)
    if abs(y @ ref) > 0.99:
        ref = X
    x = norm(np.cross(y, ref))
    return np.stack([x, y, np.cross(x, y)], 1)


def sat(x):
    return np.clip(x, 0, 1)


def ease(x):
    a = sat(x)
    return a * a * (3 - 2 * a)


def mix(a, b, x):
    return A(a) * (1 - x) + A(b) * x


def col(c):
    if isinstance(c, str):
        return np.array(list(bytes.fromhex(c))) / 255.0
    return np.array(c) * np.ones(3)


def lit(c, v):
    return col(c) * v


def normals(p, f):
    a, b, c = p[f].transpose(1, 0, 2)
    face = norm(np.cross(b - a, c - a))
    n = np.zeros_like(p, dtype=float)
    for i in range(3):
        np.add.at(n, f[:, i], face)
    return norm(n), face


def tri(q):
    return np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


def uvquad(u=1, v=1):
    return A([[0, 0], [u, 0], [u, v], [0, v]])


class Mesh:
    def __init__(self):
        self.batches = defaultdict(list)
        self.rot = np.eye(3)
        self.pos = O

    @contextmanager
    def at(self, pos=O, rot=None):
        if rot is None:
            rot = np.eye(3)
        r, t = self.rot, self.pos
        self.rot, self.pos = r @ rot, t + r @ pos
        yield self
        self.rot, self.pos = r, t

    def mesh(self, p, f, uv, c, tex="grain", soft=0.0, spec=0.0, n=None):
        p = A(p)
        f = A(f)
        uv = A(uv)
        if f.shape[1] == 4:
            f = tri(f)
            if uv.ndim == 3:
                uv = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])
            # A row converging to a pole has one real face per wedge.
            # Keep the split UVs there without submitting zero-area faces.
            a, b, d = p[f].transpose(1, 0, 2)
            valid = np.linalg.norm(np.cross(b - a, d - a), axis=1) > 1e-12
            f = f[valid]
            if uv.ndim == 3:
                uv = uv[valid]
        if uv.ndim == 2:
            uv = uv[f]
        if n is None:
            nv, nf = normals(p, f)
            n = mix(nf[:, None, :], nv[f], soft)
        elif n.ndim == 2:
            n = n[f]
        rgb = col(c)
        if rgb.ndim == 2:
            rgb = rgb[f]
        v = np.empty((*f.shape, 12), np.float32)
        v[:, :, :3] = (p @ self.rot.T + self.pos)[f]
        v[:, :, 3:6] = n @ self.rot.T
        v[:, :, 6:8] = uv
        v[:, :, 8:11] = rgb
        v[:, :, 11] = A(spec)[f] if np.ndim(spec) else spec
        self.batches[tex].append(v.reshape(-1, 12))

    def quad(self, p, c, tex="grain", tile=(1, 1), ofs=(0, 0), spec=0, uv=None):
        if uv is None:
            uv = uvquad(*tile) + ofs
        self.mesh(p, [[0, 1, 2, 3]], uv, c, tex, spec=spec)

    def box(self, center, size, c, tex="grain", scale=1, spec=0, ofs=(0, 0), rot=None):
        d = A(size)
        p = (
            A([[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1], [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]])
            - 0.5
        ) * d
        if rot is not None:
            p = p @ rot.T
        q = [[0, 1, 2, 3], [5, 4, 7, 6], [4, 0, 3, 7], [1, 5, 6, 2], [3, 2, 6, 7], [4, 5, 1, 0]]
        u = [uvquad(*(d[list(pair)] * scale)) for pair in [(0, 1), (2, 1), (0, 2)]]
        self.mesh(p + center, q, A([u[0], u[0], u[1], u[1], u[2], u[2]]) + ofs, c, tex, spec=spec)

    def rings(self, p, c, tex="grain", soft=0.4, spec=0, tile=(1, 1), ofs=(0, 0), v=None):
        b, n, _ = p.shape
        idx = np.arange(b * n).reshape(b, n)
        i = idx[:-1].ravel()
        k = np.roll(idx[:-1], -1, axis=1).ravel()
        f = np.stack([i, k, k + n, i + n], 1)
        if v is None:
            v = np.linspace(0, 1, b)
        u = np.arange(n) / n
        a = np.stack(np.meshgrid(u, v), axis=2)
        uv = (
            a[:-1].reshape(-1, 2)[:, None, :]
            + uvquad(1 / n, 1)[None, :, :]
            * np.stack([np.ones(len(i)), np.repeat(np.diff(v), n)], axis=1)[:, None, :]
        )
        cc = col(c)
        if cc.ndim == 2 and len(cc) == b:
            cc = cc.repeat(n, axis=0)
        self.mesh(p.reshape(-1, 3), f, uv * tile + ofs, cc, tex, soft, spec)

    def lathe(
        self,
        base,
        profile,
        c,
        tex="grain",
        sides=12,
        soft=0.4,
        spec=0,
        tile=(1, 1),
        ofs=(0, 0),
        v=None,
        phase=0.0,
        power=1.0,
    ):
        a = np.arange(sides) * 2 * pi / sides + phase
        x, z = [np.sign(d) * np.abs(d) ** power for d in [np.sin(a), np.cos(a)]]
        p = []
        for r in profile:
            y, rx = r[:2]
            rz = r[2] if len(r) > 2 else rx
            pos = A([*r[3:]]) if len(r) > 3 else (0, 0)
            p.append(np.stack([x * rx + pos[0], y + 0 * x, z * rz + pos[1]], 1))
        self.rings(A(p) + base, c, tex, soft, spec, tile, ofs, v)

    def tube(self, pts, r, c, tex="grain", sides=8, soft=0.45, spec=0, tile=(1, 1), ref=Z, cap=True):
        pts = A(pts)
        r = np.broadcast_to(r, (len(pts),))
        dy = norm(np.diff(pts, axis=0))
        dy = norm(np.vstack([dy[0], dy[:-1] + dy[1:], dy[-1]]))
        ring = []
        a = np.arange(sides) * 2 * pi / sides
        for pos, y, rr in zip(pts, dy, r):
            rot = align(y, ref)
            ref = rot[:, 2]
            ring.append(pos + rr * (np.sin(a)[:, None] * rot[:, 0] + np.cos(a)[:, None] * ref))
        v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        v /= max(1e-7, v[-1])
        if cap:
            ring = [np.tile(pts[0], (sides, 1))] + ring + [np.tile(pts[-1], (sides, 1))]
            v = np.r_[0, v, 1]
            if not isinstance(c, str) and np.ndim(c) == 2:
                c = np.vstack([c[0], c, c[-1]])
        self.rings(A(ring), c, tex, soft, spec, tile, v=v)

    def ball(self, p, r, c, tex="grain", sides=10, soft=0.75, spec=0):
        x, y, z = np.ones(3) * r
        self.lathe(
            p,
            [
                (y * sin(a), x * cos(a), z * cos(a))
                for a in np.linspace(-pi / 2, pi / 2, sides // 2 + 2)
            ],
            c,
            tex,
            sides,
            soft,
            spec,
        )

    def pack(self):
        return {k: np.concatenate(v) for k, v in self.batches.items()}
