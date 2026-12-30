"""Small Y-up mesh builder for the V4 look. Metres, right-handed; +Z is the front of a face.

A vertex is twelve floats: position, normal, map coordinate, colour and a material tag.  The
tag selects the painting and light class in `light.glsl`; batches are keyed by map name.
"""

from collections import defaultdict
from contextlib import contextmanager
from functools import lru_cache
from math import cos, pi, sin, sqrt
from math import radians as rad

import numpy as np

A = np.asarray
X, Y, Z = np.eye(3)
O = np.zeros(3)
Rng = np.random.default_rng


def length(v):
    """`np.linalg.norm(v, axis=-1, keepdims=True)` of XYZ doubles: the squares, summed left to right."""
    if type(v) is np.ndarray and v.dtype == np.float64 and v.ndim and v.shape[-1] == 3:
        s = v * v
        return np.sqrt((s[..., 0] + s[..., 1]) + s[..., 2])[..., None]
    return np.linalg.norm(v, axis=-1, keepdims=True)


def norm(v):
    """Scale XYZ vectors to unit length."""
    if type(v) is np.ndarray and v.shape == (3,) and v.dtype == np.float64:
        x, y, z = v.tolist()
        return v / (sqrt((x * x + y * y) + z * z) + 1.0e-12)
    return v / (length(v) + 1.0e-12)


def rx(a):
    """Rotation matrix of a degrees about X. A positive angle tips the front, +Z, down."""
    c, s = cos(rad(a)), sin(rad(a))
    return A([[1.0, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    """Rotation matrix of a degrees about Y. A positive angle turns the front, +Z, towards +X."""
    c, s = cos(rad(a)), sin(rad(a))
    return A([[c, 0, s], [0, 1.0, 0], [-s, 0, c]])


def rz(a):
    """Rotation matrix of a degrees about Z. A positive angle raises +X."""
    c, s = cos(rad(a)), sin(rad(a))
    return A([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def cross3(a, b):
    """Cross product of two individual XYZ vectors without NumPy axis dispatch."""
    x, y, z = a
    i, j, k = b
    return A([y * k - z * j, z * i - x * k, x * j - y * i])


def cross(u, v):
    """`np.cross` of rows of XYZ: the same six products and three differences, without axis dispatch."""
    x, y, z = u.T
    i, j, k = v.T
    out = np.empty(u.shape, np.promote_types(u.dtype, v.dtype))
    np.subtract(y * k, z * j, out=out[:, 0])
    np.subtract(z * i, x * k, out=out[:, 1])
    np.subtract(x * j, y * i, out=out[:, 2])
    return out


def align(y, ref=Z):
    """Rotation matrix whose Y axis points along y and whose Z axis stays close to ref."""
    y = norm(y)
    if abs(y @ ref) > 0.99:
        ref = X
    x = norm(cross3(y, ref))
    return np.stack([x, y, cross3(x, y)], 1)


def sat(x):
    """Clip to 0 to 1."""
    return np.clip(x, 0, 1)


def ease(x):
    """Smooth start and stop as x goes from 0 to 1, held outside."""
    a = sat(x)
    return a * a * (3 - 2 * a)


def mix(a, b, x):
    """Blend from a at x = 0 to b at x = 1."""
    return A(a) * (1 - x) + A(b) * x


def col(c):
    """An RGB colour from a hex string without #, one grey level or three numbers from 0 to 1."""
    if isinstance(c, str):
        return np.array(list(bytes.fromhex(c))) / 255.0
    return np.array(c) * np.ones(3)


def lit(c, v):
    """A colour, v times as bright."""
    return col(c) * v


def normals(p, f, raw=None):
    """Vertex normals and unit face normals. `raw` is the faces' cross products, if the caller has them."""
    if raw is None:
        a, b, c = p[f].transpose(1, 0, 2)
        raw = cross(b - a, c - a)
    face = norm(raw)
    n = np.zeros_like(p, dtype=float)
    try:
        corner = f.T.ravel()
        spread = np.concatenate((face, face, face))
        for k in range(3):
            n[:, k] = np.bincount(corner, spread[:, k], len(p))
    except (TypeError, ValueError):
        n[:] = 0
        for i in range(3):
            np.add.at(n, f[:, i], face)
    return norm(n), face


def tri(q):
    """Two triangles for each four-cornered face."""
    return np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


def uvquad(u=1, v=1):
    """Map coordinates of one face, repeating the texture u times across and v times up."""
    return A([[0, 0], [u, 0], [u, v], [0, v]])


@lru_cache(maxsize=64)
def _ring_faces(b, n):
    idx = np.arange(b * n).reshape(b, n)
    i = idx[:-1].ravel()
    k = np.roll(idx[:-1], -1, axis=1).ravel()
    return np.stack([i, k, k + n, i + n], 1)


@lru_cache(maxsize=64)
def _ring_uv(b, n, v):
    if v is None:
        v = np.linspace(0, 1, b)
    u = np.arange(n) / n
    a = np.stack(np.meshgrid(u, v), axis=2)
    return (
        a[:-1].reshape(-1, 2)[:, None, :]
        + uvquad(1 / n, 1)[None, :, :]
        * np.stack([np.ones((b - 1) * n), np.repeat(np.diff(v), n)], axis=1)[:, None, :]
    )


class Mesh:
    """Painted triangles, gathered by texture. tex names the map, soft runs from flat faces at 0 to smooth ones at 1 and spec is the material tag."""

    def __init__(self):
        self.batches = defaultdict(list)
        self.rot = np.eye(3)
        self.pos = O

    @contextmanager
    def at(self, pos=O, rot=None):
        """A with block that draws everything inside it at pos, turned by rot. Blocks nest."""
        if rot is None:
            rot = np.eye(3)
        r, t = self.rot, self.pos
        self.rot, self.pos = r @ rot, t + r @ pos
        yield self
        self.rot, self.pos = r, t

    def mesh(self, p, f, uv, c, tex="grain", soft=0.0, spec=0.0, n=None):
        """Add triangles or four-cornered faces: points, faces, map coordinates for each point or corner, and one colour or one for each point."""
        p = A(p)
        f = A(f)
        uv = A(uv)
        raw = None
        if f.shape[1] == 4:
            f = tri(f)
            if uv.ndim == 3:
                uv = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])
            a, b, d = p[f].transpose(1, 0, 2)
            raw = cross(b - a, d - a)
            valid = length(raw)[:, 0] > 1e-12
            if not valid.all():
                f = f[valid]
                raw = raw[valid]
                if uv.ndim == 3:
                    uv = uv[valid]
        if uv.ndim == 2:
            uv = uv[f]
        if n is None:
            nv, nf = normals(p, f, raw)
            n = mix(nf[:, None, :], nv[f], soft)
        elif n.ndim == 2:
            n = n[f]
        rgb = col(c)
        if rgb.ndim == 2:
            rgb = rgb[f]
        self._place(p, f, n, uv, rgb, tex, spec)

    def _place(self, p, f, n, uv, rgb, tex, spec):
        v = np.empty((*f.shape, 12), np.float32)
        v[:, :, :3] = (p @ self.rot.T + self.pos)[f]
        if n.shape[1:] == (3, 3):
            v[:, :, 3:6] = (n.reshape(-1, 3) @ self.rot.T).reshape(n.shape)
        else:
            v[:, :, 3:6] = n @ self.rot.T
        v[:, :, 6:8] = uv
        v[:, :, 8:11] = rgb
        v[:, :, 11] = A(spec)[f] if np.ndim(spec) else spec
        self.batches[tex].append(v.reshape(-1, 12))

    def quad(self, p, c, tex="grain", tile=(1, 1), ofs=(0, 0), spec=0, uv=None):
        """Add one flat face from four corners, anticlockwise as seen from the front."""
        if uv is None:
            uv = uvquad(*tile) + ofs
        self.mesh(p, [[0, 1, 2, 3]], uv, c, tex, spec=spec)

    def box(self, center, size, c, tex="grain", scale=1, spec=0, ofs=(0, 0), rot=None):
        """Add a box of a size around its centre. scale is texture repeats per metre."""
        d = A(size)
        p = (
            A([[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1], [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]]) - 0.5
        ) * d
        if rot is not None:
            p = p @ rot.T
        q = [[0, 1, 2, 3], [5, 4, 7, 6], [4, 0, 3, 7], [1, 5, 6, 2], [3, 2, 6, 7], [4, 5, 1, 0]]
        u = [uvquad(*(d[list(pair)] * scale)) for pair in [(0, 1), (2, 1), (0, 2)]]
        self.mesh(p + center, q, A([u[0], u[0], u[1], u[1], u[2], u[2]]) + ofs, c, tex, spec=spec)

    def rings(self, p, c, tex="grain", soft=0.4, spec=0, tile=(1, 1), ofs=(0, 0), v=None):
        """Add a skin over stacked closed rings, given as rings by points by XYZ, with one colour or one for each ring."""
        b, n, _ = p.shape
        f = _ring_faces(b, n)
        uv = _ring_uv(b, n, None if v is None else tuple(v))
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
        """Turn a profile of (height, radius) rows around the Y axis at base. A row can add a second radius for Z and an x, z shift, and power below 1 squares the outline."""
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
        """Add a round tube along points, with one radius or one for each point. cap closes both ends."""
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
        """Add a ball around p, or an egg shape when r gives three radii."""
        x, y, z = np.ones(3) * r
        self.lathe(
            p,
            [(y * sin(a), x * cos(a), z * cos(a)) for a in np.linspace(-pi / 2, pi / 2, sides // 2 + 2)],
            c,
            tex,
            sides,
            soft,
            spec,
        )

    def pack(self):
        """Join everything drawn so far into one vertex array for each texture."""
        return {k: np.concatenate(v) for k, v in self.batches.items()}


class Rigid(Mesh):
    """Prepare a part in one local frame. Defer the transform and float32 conversion until draw."""

    def __init__(self):
        super().__init__()
        self.parts = []

    def _place(self, *part):
        assert np.array_equal(self.rot, np.eye(3)) and np.array_equal(self.pos, O)
        self.parts.append(part)

    def draw(self, mesh):
        """Add the prepared part to a mesh at the place that mesh is drawing at."""
        for part in self.parts:
            mesh._place(*part)


class Tubes:
    """Uncapped tubes with fixed radii and moving centre lines, in submission order."""

    def __init__(self, specs):
        self.count = len(specs)
        width = max(len(r) for r, _, _ in specs)
        self.prev = np.maximum(np.arange(width) - 1, 0)
        self.next = np.minimum(np.arange(width), np.array([len(r) - 2 for r, _, _ in specs])[:, None])
        self.rows = np.arange(self.count)[:, None]
        points, radius, angles, colours, faces, cells = [], [], [], [], [], []
        charts = []
        offset = 0
        for i, (r, sides, colour) in enumerate(specs):
            ring = np.arange(len(r) * sides).reshape(-1, sides)
            j = ring[:-1].ravel()
            k = np.roll(ring[:-1], -1, axis=1).ravel()
            faces.append(tri(np.stack([j, k, k + sides, j + sides], 1)) + offset)
            points.extend(i * width + ring.ravel() // sides)
            radius.extend(np.repeat(r, sides))
            angles.extend((ring.ravel() % sides) * 2 * pi / sides)
            colours.extend(colour.repeat(sides, axis=0))
            cells.append((i, len(r), sides))
            for corners in ([0, 1, 2], [0, 2, 3]):
                u, end = uvquad(1 / sides, 1)[corners].T
                charts.append(((j % sides / sides)[:, None] + u, i, j // sides, end))
            offset += ring.size
        self.points = A(points)
        self.radius = A(radius)[:, None]
        self.sn = np.sin(angles)[:, None]
        self.cs = np.cos(angles)[:, None]
        self.colour = A(colours)
        self.faces = np.concatenate(faces)
        self.u = np.concatenate([u for u, *_ in charts])
        self.line = np.concatenate([np.full(len(row), i) for _, i, row, _ in charts])
        self.row = np.concatenate([row for _, _, row, _ in charts])
        self.end = np.concatenate([np.broadcast_to(end, u.shape) for u, _, _, end in charts])
        self.tips = A([n - 1 for _, n, _ in cells])

    def draw(self, m, lines, tex, soft, spec, tile):
        """Add every tube to a mesh along this frame's centre lines."""
        delta = np.diff(lines, axis=1)
        unit = norm(delta)
        tangent = unit[:, self.prev] + unit[self.rows, self.next]
        tangent[:, 0] = unit[:, 0]
        indices = np.arange(self.count)
        tangent[indices, self.tips] = unit[indices, self.tips - 1]
        y = norm(norm(tangent))
        x, z = np.empty_like(y), np.empty_like(y)
        ref = np.broadcast_to(Z, y[:, 0].shape)
        for j, axis in enumerate(y.transpose(1, 0, 2)):
            pole = np.where((np.abs((axis * ref).sum(1)) > 0.99)[:, None], X, ref)
            x[:, j] = norm(cross(axis, pole))
            ref = z[:, j] = cross(x[:, j], axis)
        pts = lines.reshape(-1, 3)[self.points]
        rings = pts + self.radius * (
            self.sn * x.reshape(-1, 3)[self.points] + self.cs * z.reshape(-1, 3)[self.points]
        )
        arcs = np.zeros(lines.shape[:2])
        arcs[:, 1:] = np.cumsum(np.linalg.norm(delta, axis=2), axis=1)
        v = arcs / np.maximum(1e-7, arcs[indices, self.tips, None])
        start = v[self.line, self.row]
        span = np.diff(v, axis=1)[self.line, self.row]
        chart = np.stack([self.u, start[:, None] + self.end * span[:, None]], axis=2) * tile
        m.mesh(rings, self.faces, chart, self.colour, tex, soft, spec)
