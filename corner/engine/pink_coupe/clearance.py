"""Broad phase and non-coplanar triangle crossings for the packaging checks."""

import pink_coupe as coupe
import numpy as np

CLOSED = coupe.Controls()


def triangles(name, controls=CLOSED, tex=None, tags=None):
    meta = coupe.RIG["parts"][name]
    data = coupe._load(meta["file"])[name]
    v = data[tex] if tex else np.vstack(list(data.values()))
    if tags is not None:
        v = v[np.isin(v[:, 11], tags)]
    return (v[:, :3] @ controls.rotation(meta["joint"]).T + meta["pivot"]).reshape(-1, 3, 3)


def _pairs(a, b):
    # Sweep short slabs in Y, prune on X/Z, then test only overlapping boxes.
    amin, amax = a.min(1), a.max(1)
    bmin, bmax = b.min(1), b.max(1)
    pick = np.where(((amin <= bmax.max(0)) & (amax >= bmin.min(0))).all(1))[0]
    for group in np.array_split(pick[np.argsort(amin[pick, 1])], len(pick) // 128 + 1):
        if not len(group):
            continue
        sub = np.where((bmin[:, 1] <= amax[group, 1].max()) & (bmax[:, 1] >= amin[group, 1].min()))[0]
        low, high = amin[group], amax[group]
        hit = np.ones((len(group), len(sub)), bool)
        for k in (0, 2, 1):
            hit &= (low[:, None, k] <= bmax[sub, k]) & (high[:, None, k] >= bmin[sub, k])
        i, j = np.where(hit)
        if len(i):
            yield group[i], sub[j]


def _intersect(a, b):
    # Segment-plane test followed by barycentric coordinates.
    p, q, r = b.transpose(1, 0, 2)
    u, v = q - p, r - p
    n = np.cross(u, v)

    def dots(x, y):
        return np.einsum("ij,ij->i", x, y)

    d = np.einsum("ijk,ik->ij", a - p[:, None], n)
    det = dots(n, n)
    for i in range(3):
        j = (i + 1) % 3
        denom = d[:, i] - d[:, j]
        t = np.divide(d[:, i], denom, out=np.zeros_like(denom), where=abs(denom) > 1e-18)
        pt = a[:, i] + (a[:, j] - a[:, i]) * t[:, None]
        s = dots(np.cross(pt - p, v), n)
        h = dots(np.cross(u, pt - p), n)
        hits = (d[:, i] * d[:, j] < 0) & (t > 1e-6) & (t < 1 - 1e-6) & (s > 0) & (h > 0) & (s + h < det)
        if hits.any():
            yield pt[hits]


def crossings(a, b):
    points = []
    for i, j in _pairs(a, b):
        points.extend(_intersect(a[i], b[j]))
        points.extend(_intersect(b[j], a[i]))
    return np.vstack(points) if points else np.empty((0, 3))
