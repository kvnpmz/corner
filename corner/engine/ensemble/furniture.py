"""World-space table and cushion hooks for a seated ensemble figure, at any heading."""

from dataclasses import dataclass

import numpy as np
from model import ease


@dataclass(frozen=True)
class Surface:
    """Horizontal rectangle in metres. x and z locate its centre."""

    x: float
    z: float
    width: float
    depth: float
    height: float
    turn: float = 0.0

    def __post_init__(self):
        if self.width <= 0 or self.depth <= 0:
            raise ValueError("surface dimensions must be positive")

    def local(self, q):
        """Points in the surface's own axes, with its centre at x, z."""
        if not self.turn:
            return q
        a = np.radians(self.turn)
        x, z = q[:, 0] - self.x, q[:, 2] - self.z
        return np.stack([self.x + x * np.cos(a) - z * np.sin(a), q[:, 1], self.z + x * np.sin(a) + z * np.cos(a)], 1)

    def margins(self, q):
        q = self.local(q)
        return self.width / 2 - abs(q[:, 0] - self.x), self.depth / 2 - abs(q[:, 2] - self.z)


def clipped_y(tris, z, front=True):
    """Y extremes over a half-space include vertices created by cutting each edge."""
    v = tris.astype(float)
    p = v.reshape(-1, 3)
    q = np.roll(v, 1, axis=1).reshape(-1, 3)
    cross = (p[:, 2] > z) != (q[:, 2] > z)
    a = p[cross]
    d = q[cross] - a
    cuts = a[:, 1] + d[:, 1] * (z - a[:, 2]) / d[:, 2]
    keep = p[:, 2] >= z if front else p[:, 2] <= z
    return np.r_[p[keep, 1], cuts]


def hooks(pose, table, seat, *, seat_min=None, facing=0.0):
    """Install before build and dress. seat_min excludes the shins under the pad.

    facing is the sitter's heading. Cloth lifts over the table's edge in front of them well before
    it gets there, and only just before it at the sides.
    """
    if seat_min is None:
        seat_min = seat.height - 0.157
    ahead = np.cos(np.radians(facing - table.turn)) ** 2
    reach = [(0.024 * (1 - u) + 0.110 * u, 0.024 * (1 - u) + 0.035 * u) for u in (1 - ahead, ahead)]

    def press(world):
        x, z = table.margins(world)
        (wide, soft), (deep, gentle) = reach
        on = ease((z + deep) / gentle) * ease((x + wide) / soft)
        world[:, 1] += on * np.maximum(0, table.height + 0.002 - world[:, 1])

    def press_coat(world, faces):
        press(world)
        i = faces.ravel()
        j = np.roll(faces, 1, axis=1).ravel()
        floor = table.height + 0.0007
        y = world[:, 1]
        flat = table.local(world)
        x, z = table.margins(world)
        inside = (x >= 0) & (z >= -0.0015)
        y[inside] = np.maximum(y[inside], floor)
        for a, b in ((i, j), (j, i)):
            low = (y[a] < floor) & inside[b]
            u, v = a[low], b[low]
            if not len(u):
                continue
            enter = np.zeros(len(u))
            for axis, centre, half in ((0, table.x, table.width / 2), (2, table.z, table.depth / 2 + 0.0015)):
                d = flat[u, axis] - centre
                delta = flat[v, axis] - flat[u, axis]
                t = np.divide(np.sign(d) * half - d, delta, out=np.zeros_like(d), where=abs(d) > half)
                enter = np.maximum(enter, t)
            np.maximum.at(y, v, y[u] + (floor - y[u]) / enter)

    def touch(side, q):
        x, z = table.margins(q)
        over = (x >= 0) & (z >= -0.004)
        q[over, 1] = np.maximum(q[over, 1], table.height + 0.0005)

    def cushion(q):
        x, z = seat.margins(q)
        inside = (x >= 0) & (z >= 0) & (q[:, 1] > seat_min)
        q[inside, 1] = np.maximum(q[inside, 1], seat.height)

    pose.update(press=press, press_coat=press_coat, touch=touch, cushion=cushion, seat_key=(seat, seat_min))
    return pose


def around(pose, tables, seat=None):
    """Keep cloth and hands above every table within reach, and an actor's legs on their seat."""
    root, facing = pose["P"]["root"], np.degrees(np.arctan2(pose["R"]["root"][0, 2], pose["R"]["root"][2, 2]))
    here = root[None]
    close = [t for t in tables if min(t.margins(here)[0][0], t.margins(here)[1][0]) > -0.9]
    found = []
    for table in close or ([Surface(root[0], root[2], 1e-3, 1e-3, -9.0)] if seat else []):
        part = {}
        hooks(part, table, seat or Surface(root[0], root[2], 1e-3, 1e-3, -9.0), facing=facing)
        found.append(part)
    if not found:
        return pose

    def each(name):
        def run(*args):
            for part in found:
                part[name](*args)
        return run

    if close:
        pose.update({name: each(name) if len(close) > 1 else found[0][name] for name in ("press", "press_coat", "touch")})
    if seat:
        pose.update(cushion=found[0]["cushion"], seat_key=found[0]["seat_key"])
    return pose
