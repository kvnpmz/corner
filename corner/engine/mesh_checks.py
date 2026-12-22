"""Clearance and costume checks on posed world-space meshes, in metres.

The crossing test checks surfaces, not containment. A coplanar face or an
edge ending on a face is allowed. Set include_edges to count a piercing
on the boundary of the opposing face as well as in its interior.
"""

from functools import partial

import numpy as np


def triangles(mesh):
    """Accept a Mesh, packed texture mapping, batch list, vertex block or XYZ triangles."""
    if hasattr(mesh, "pack"):
        mesh = mesh.pack()
    if hasattr(mesh, "values"):
        mesh = list(mesh.values())
    if isinstance(mesh, (list, tuple)):
        if not mesh:
            return np.empty((0, 3, 3))
        mesh = np.concatenate(mesh)
    v = np.asarray(mesh)
    if v.ndim == 3 and v.shape[1:] == (3, 3):
        xyz = v
    elif v.ndim == 2 and v.shape[1] >= 3:
        xyz = v[:, :3].reshape(-1, 3, 3)
    else:
        raise ValueError("expected a triangle mesh")
    if not np.isfinite(xyz).all():
        raise ValueError("non-finite mesh")
    return xyz.astype(float, copy=False)


def raised(mesh, height):
    """Keep whole triangles with any point higher than the ground or shadow plane."""
    t = triangles(mesh)
    return t[t[:, :, 1].max(1) > height]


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


def _intersect(a, b, include_edges, end_margin):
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
        inside = (s >= 0) & (h >= 0) & (s + h <= det) if include_edges else (s > 0) & (h > 0) & (s + h < det)
        hits = (d[:, i] * d[:, j] < 0) & (t > end_margin) & (t < 1 - end_margin) & inside
        if hits.any():
            yield pt[hits]


def _points(a, b, include_edges, end_margin):
    a, b = triangles(a), triangles(b)
    if not len(a) or not len(b):
        return
    for i, j in _pairs(a, b):
        yield from _intersect(a[i], b[j], include_edges, end_margin)
        yield from _intersect(b[j], a[i], include_edges, end_margin)


def crossings(a, b, *, include_edges=False, end_margin=0.0):
    """XYZ hits in both directions. end_margin is a fraction of each edge."""
    points = list(_points(a, b, include_edges, end_margin))
    return np.vstack(points) if points else np.empty((0, 3))


def hits(a, b, *, include_edges=False):
    """Count edge crossings without storing their positions."""
    return sum(map(len, _points(a, b, include_edges, 0.0)))


def separate(a, b, frame, label, *, include_edges=False):
    """Require two nonempty meshes and stop on their first crossing."""
    a, b = triangles(a), triangles(b)
    if not len(a) or not len(b):
        raise AssertionError((label, frame, "empty mesh"))
    if next(_points(a, b, include_edges, 0.0), None) is not None:
        raise AssertionError((label, frame, "crossing"))


def records(arr):
    a = np.ascontiguousarray(arr)
    return a.view("V" + str(a.itemsize * a.shape[-1])).ravel()


def boundary(q):
    """Unindexed GPU vertices. Weld identical positions and walk each boundary."""
    _, idx, inv = np.unique(records(q.reshape(-1, 3)), return_index=True, return_inverse=True)
    f = inv.reshape(-1, 3)
    edges = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    ends, mult = np.unique(edges[:, 0] * len(idx) + edges[:, 1], return_counts=True)
    if not len(mult) or max(mult) > 2:
        raise ValueError("empty or non-manifold surface")
    adj = {}
    for code in ends[mult == 1]:
        u, v = divmod(int(code), len(idx))
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set()).add(u)
    if any(len(x) != 2 for x in adj.values()):
        raise ValueError("open or branched boundary")
    loops = []
    while adj:
        u = next(iter(adj))
        loop = []
        while u in adj:
            loop.append(u)
            other = adj.pop(u)
            u = next((v for v in other if v in adj), None)
        loops.append(q.reshape(-1, 3)[idx[loop]])
    return sorted(loops, key=len)


def paired(one, two):
    d = np.linalg.norm(one[:, None] - two[None, :], axis=-1)
    return float(max(d.min(0).max(), d.min(1).max()))


def join_report(head, band, coat=None):
    """Check the ensemble's 42-point neckline, plus both cuffs and hem for a suit."""
    from ensemble.figure import N

    loops = [boundary(triangles(v)) for v in (head, band)]
    expected = [[N], [N, N]]
    if coat is not None:
        loops.append(boundary(triangles(coat)))
        expected.append([20, 20, N, 60])
    sizes = [list(map(len, group)) for group in loops]
    if sizes != expected:
        raise ValueError(f"boundary sizes {sizes}, expected {expected}")
    h = loops[0][0]
    top, low = sorted(loops[1], key=lambda x: paired(h, x))
    gap = paired(h, top)
    if coat is not None:
        gap = max(gap, paired(low, loops[2][2]))
    return sizes, gap


def examine(pose, mesh, maps, *, floor=0.0):
    """Inspect a dressed ensemble Mesh before packing loses the batch boundaries.

    A dress has a collar but no separate coat. Shoes precede added props using
    the same map. floor may be a height or a function of the shoe vertices.
    """
    g = mesh.batches
    packed = mesh.pack()
    if not all(np.isfinite(v).all() for v in packed.values()):
        raise ValueError("non-finite costume data")
    t = triangles(packed)
    u, v, w = t.transpose(1, 0, 2)
    double = np.linalg.norm(np.cross(v - u, w - u), axis=1)
    keys = np.sort(records(t.reshape(-1, 3)).reshape(-1, 3), axis=1)
    duplicate = len(t) - len(np.unique(records(keys)))

    def parts(name, count):
        batches = g.get(maps[name], ())
        if len(batches) < count:
            raise ValueError(f"missing {name} batches")
        return triangles(batches[:count])

    suited = "coat" in pose
    head, band = parts("head", 1), parts("band", 1)
    loops, gap = join_report(head, band, parts("coat", 1) if suited else None)
    # Figure.seated packs both shoes together when the cushion hook is active.
    shoe_batches = 2 if suited else 4
    if suited and "seat_key" in pose:
        shoe_batches = 1
    feet = parts("shoes", shoe_batches).reshape(-1, 3)
    level = floor(feet) if callable(floor) else floor
    sole = float(np.min(feet[:, 1] - level))
    if not np.isfinite(sole):
        raise ValueError("non-finite ground clearance")
    return {
        "triangles": len(t),
        "loops": loops,
        "zero": int((double < 1e-12).sum()),
        "duplicates": duplicate,
        "join": gap,
        "sole": sole,
    }


def audit(play, frames=None, *, pairs=None, floor=0.0, strict=True, include_edges=False):
    """Check every visible figure in a loaded directed player, once per requested frame.

    pairs(frame, people) yields (actor, label, left, right) with people mapping
    IDs to (pose, Mesh). floor may be a constant or floor(actor, frame, xyz).
    Each worst measurement is (value, frame). Use strict=False to inspect failures.
    """
    results = {}
    for f in range(play.N) if frames is None else frames:
        people = {k: play.person(k, f) for k in play.cut[f]["visible"]}
        for k, (pose, mesh) in people.items():
            info = results.setdefault(k, {"frames": 0, "worst": {}, "issues": []})
            info["frames"] += 1
            level = partial(floor, k, f) if callable(floor) else floor
            try:
                report = examine(pose, mesh, play.cast[k].design["maps"], floor=level)
            except ValueError as error:
                info["issues"].append((f, str(error)))
                continue
            for name in ("sole", "zero", "duplicates", "join"):
                value = report[name]
                worst = info["worst"]
                if name not in worst or (
                    value < worst[name][0] if name == "sole" else value > worst[name][0]
                ):
                    worst[name] = (value, f)
        if pairs:
            for k, label, left, right in pairs(f, people):
                try:
                    separate(left, right, f, label, include_edges=include_edges)
                except (AssertionError, ValueError) as error:
                    results[k]["issues"].append((f, label, str(error)))
    if strict:
        for k, info in results.items():
            w = info["worst"]
            if (
                info["issues"]
                or w["zero"][0]
                or w["duplicates"][0]
                or w["join"][0] >= 1e-9
                or w["sole"][0] < -1e-6
            ):
                raise AssertionError((k, w, info["issues"][:5]))
    return results
