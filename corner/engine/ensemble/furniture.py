"""World-space table and cushion hooks for a seated ensemble figure facing +Z."""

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

    def __post_init__(self):
        if self.width <= 0 or self.depth <= 0:
            raise ValueError("surface dimensions must be positive")

    def margins(self, q):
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


def hooks(pose, table, seat, *, seat_min=None):
    """Install before build and dress. seat_min excludes the shins under the pad."""
    if seat_min is None:
        seat_min = seat.height - 0.157

    def press(world):
        x, z = table.margins(world)
        on = ease((z + 0.110) / 0.035) * ease((x + 0.024) / 0.024)
        world[:, 1] += on * np.maximum(0, table.height + 0.002 - world[:, 1])

    def press_coat(world, faces):
        press(world)
        # Cut long edges at the table lip. Raise the inside end enough
        # to clear the whole sloping edge, keeping the outside end in place.
        i = faces.ravel()
        j = np.roll(faces, 1, axis=1).ravel()
        floor = table.height + 0.0007
        y = world[:, 1]
        x, z = table.margins(world)
        inside = (x >= 0) & (z >= -0.0015)
        y[inside] = np.maximum(y[inside], floor)
        for a, b in ((i, j), (j, i)):
            low = (y[a] < floor) & inside[b]
            u, v = a[low], b[low]
            if not len(u):
                continue
            # Parameter from the outside vertex to the last entering plane.
            enter = np.zeros(len(u))
            for axis, centre, half in ((0, table.x, table.width / 2), (2, table.z, table.depth / 2 + 0.0015)):
                d = world[u, axis] - centre
                delta = world[v, axis] - world[u, axis]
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
