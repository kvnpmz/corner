"""Asset builder. Distances in metres, Y up, front along Z."""

from stage import A, rot, unit, ball, tube, box, pi, cos, sin, radians
from motion import ease, keys, mix, pulse
import numpy as np
from functools import lru_cache
from contextlib import contextmanager

O = np.zeros(3)
X, Y, Z = np.eye(3)
AXIS = rot(0, -49)
SCALE = 0.755
ORIGIN = A([0, 1, 0])


def world(v):
    return ORIGIN + SCALE * (A(v) @ AXIS.T)


def sat(a):
    return np.clip(a, 0, 1)


def soft(a):
    u = sat(a)
    return u * u * (3 - 2 * u)


def gauss(x):
    return np.exp(-x * x)


def rgb(c):
    if isinstance(c, str):
        return np.array(list(bytes.fromhex(c)), float) / 255
    return A(c, float)


def shade(c, v):
    return rgb(c) * np.asarray(v)[..., None]


class Artwork:
    def __init__(self, b):
        self.b = b
        self.p = ORIGIN
        self.R = AXIS

    @contextmanager
    def at(self, p=O, R=np.eye(3)):
        a, r = self.p, self.R
        self.p = a + SCALE * (r @ p)
        self.R = r @ R
        try:
            yield self
        finally:
            self.p, self.R = a, r

    def grid(self, p, c, t="", m=0, uv=None, n=None, flip=False):
        p = A(p)
        if n is not None:
            n = A(n) @ self.R.T
        self.b.grid(p @ self.R.T * SCALE + self.p, rgb(c), t, m, n=n, uv=uv, flip=flip)

    def mesh(self, p, faces, c, t="", m=0, uv=None, smooth=0.8, reverse=False):
        q = A(p)[faces]
        h, w = faces.shape
        a = np.cross(q[:, 1] - q[:, 0], q[:, -1] - q[:, 0])
        if reverse:
            a = -a
        normal = np.zeros_like(p, dtype=float)
        for j in range(w):
            np.add.at(normal, faces[:, j], a)
        n = unit(mix(unit(a)[:, None], unit(normal)[faces], smooth))
        if uv is None:
            uv = np.zeros((h, w, 2))
        f = np.arange(0, h * w, w)[:, None] + ([0, 1, 2] if w == 3 else [0, 1, 2, 0, 2, 3])
        self.b.add(
            (q @ self.R.T * SCALE + self.p).reshape(-1, 3),
            (n @ self.R.T).reshape(-1, 3),
            uv.reshape(-1, 2),
            f,
            rgb(c).reshape(-1, 3),
            t,
            m,
        )

    def ball(self, p, r, c, t="", m=0, N=10, R=np.eye(3)):
        ball(self.b, self.p + self.R @ p * SCALE, A(r) * SCALE, rgb(c), t, m, N, self.R @ R)

    def rod(self, points, r, c, t="", m=0, N=8, axis=None):
        tube(
            self.b,
            self.p + A(points) @ self.R.T * SCALE,
            A(r) * SCALE,
            rgb(c),
            t,
            m,
            N,
            None if axis is None else self.R @ axis,
        )

    def box(self, p, r, c, t="", m=0, R=np.eye(3), tile=1):
        box(self.b, self.p + self.R @ p * SCALE, A(r) * SCALE, rgb(c), t, m, self.R @ R, tile)

    def panel(self, p, w, h, c, t="", m=0, R=np.eye(3), tile=1):
        q = A([[[-1, 1, 0], [1, 1, 0]], [[-1, -1, 0], [1, -1, 0]]]) * [w / 2, h / 2, 0]
        self.grid(q @ R.T + p, c, t, m, uv=A([[[0, 0], [1, 0]], [[0, 1], [1, 1]]]) * tile, flip=True)

    def lathe(self, p, rows, c, t="", m=0, N=12, R=np.eye(3), tile=1, power=1):
        a = np.linspace(-pi, pi, N + 1)
        x, z = [np.sign(u) * abs(u) ** power for u in (np.sin(a), np.cos(a))]
        q = []
        for y, rx, *args in rows:
            rz = args[0] if args else rx
            q.append(np.stack([x * rx, np.full_like(z, y), z * rz], 1))
        self.grid(A(q) @ R.T + p, c, t, m, uv=cloth(len(rows), N) * tile)


def cloth(h, N, v=None):
    if v is None:
        v = np.linspace(0, 1, h)
    return np.stack(np.meshgrid(np.linspace(0, 1, N + 1), v), -1)


def sweep(
    m, points, radii, color, t="", mode=0, N=10, side=X, values=None, tile=1, uv=None, waves=0, clamp=None
):
    p = A(points)
    axis = unit(np.gradient(p, axis=0))
    side = np.broadcast_to(side, p.shape)
    up = unit(np.cross(axis, side))
    right = unit(np.cross(up, axis))
    a = np.linspace(-pi, pi, N + 1)
    v = np.linspace(0, 1, len(p))
    w = 1 + waves * np.cos(3 * a + 6 * v[:, None])
    r = A(radii)
    if r.ndim == 1:
        r = np.stack([r, r], 1)
    normal = right[:, None] * np.sin(a)[:, None] + up[:, None] * np.cos(a)[:, None]
    q = p[:, None] + w[..., None] * (
        right[:, None] * r[:, 0, None, None] * np.sin(a)[:, None]
        + up[:, None] * r[:, 1, None, None] * np.cos(a)[:, None]
    )
    if clamp is not None:
        q = clamp(q)
    if uv is None:
        uv = cloth(len(p), N) * tile
    if values is not None:
        color = shade(color, A(values)[:, None] * np.ones(N + 1))
    m.grid(q, color, t, mode, uv=uv, n=normal)
