"""Clearance and costume checks on posed world-space meshes, in metres.

The crossing test checks surfaces, not containment. A coplanar face or an
edge ending on a face is allowed. Set include_edges to count a piercing
on the boundary of the opposing face as well as in its interior.

sweep runs the costume audit on every visible figure in every frame, plus the
crossings an episode declares. Its report names what it looked at, on which frames,
and what it left out. findings turns the problems into lines naming the frames, both
meshes and the depth, and cases gathers them by figure or pair.
"""

from functools import partial
import multiprocessing
import os
import sys
import time

import numpy as np

JOIN_LIMIT = 1e-9
SOLE_LIMIT = -0.002 - 1e-6
REACH = 0.02
CANDIDATES = 600


def _block(mesh):
    if hasattr(mesh, "pack"):
        mesh = mesh.pack()
    if hasattr(mesh, "values"):
        mesh = list(mesh.values())
    if isinstance(mesh, (list, tuple)):
        if not mesh:
            return np.empty((0, 3, 3))
        mesh = np.concatenate(mesh)
    return np.asarray(mesh)


def triangles(mesh):
    """Accept a Mesh, packed texture mapping, batch list, vertex block or XYZ triangles."""
    v = _block(mesh)
    if v.ndim == 3 and v.shape[1:] == (3, 3):
        xyz = v
    elif v.ndim == 2 and v.shape[1] >= 3:
        xyz = v[:, :3].reshape(-1, 3, 3)
    else:
        raise ValueError("expected a triangle mesh")
    if not np.isfinite(xyz).all():
        raise ValueError("non-finite mesh")
    return xyz.astype(float, copy=False)


def _facing(mesh):
    """Triangles with unit normals. Stored vertex normals win over the winding."""
    v = _block(mesh)
    xyz = triangles(v)
    if v.ndim == 2 and v.shape[1] >= 6:
        n = v[:, 3:6].astype(float).reshape(-1, 3, 3).sum(1)
    else:
        n = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
    size = np.linalg.norm(n, axis=1, keepdims=True)
    return xyz, np.divide(n, size, out=np.zeros_like(n), where=size > 0)


def raised(mesh, height):
    """Keep whole triangles with any point higher than the ground or shadow plane."""
    t = triangles(mesh)
    return t[t[:, :, 1].max(1) > height]


def _pairs(a, b):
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
    """Segment-plane test then barycentric coordinates, for edges of a against faces of b.

    Yields the crossing points, their rows in a, the edge number, the edge parameter
    and how far each edge reaches past the plane on its shorter side.
    """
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
            reach = np.minimum(abs(d[hits, i]), abs(d[hits, j])) / np.sqrt(det[hits])
            yield pt[hits], np.flatnonzero(hits), i, t[hits], reach


def _points(a, b, include_edges, end_margin):
    a, b = triangles(a), triangles(b)
    if not len(a) or not len(b):
        return
    for i, j in _pairs(a, b):
        for hit in _intersect(a[i], b[j], include_edges, end_margin):
            yield hit[0]
        for hit in _intersect(b[j], a[i], include_edges, end_margin):
            yield hit[0]


def crossings(a, b, *, include_edges=False, end_margin=0.0):
    """XYZ hits in both directions. end_margin is a fraction of each edge."""
    points = list(_points(a, b, include_edges, end_margin))
    return np.vstack(points) if points else np.empty((0, 3))


def hits(a, b, *, include_edges=False):
    """Count edge crossings without storing their positions."""
    return sum(map(len, _points(a, b, include_edges, 0.0)))


def _closest(points, tris):
    """Nearest point on each paired triangle, after Ericson's Voronoi region tests."""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    ab, ac = b - a, c - a

    def dot(x, y):
        return np.einsum("ij,ij->i", x, y)

    d1, d2 = dot(ab, points - a), dot(ac, points - a)
    d3, d4 = dot(ab, points - b), dot(ac, points - b)
    d5, d6 = dot(ab, points - c), dot(ac, points - c)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    with np.errstate(divide="ignore", invalid="ignore"):
        total = va + vb + vc
        q = a + ab * (vb / total)[:, None] + ac * (vc / total)[:, None]
        rules = [
            ((va <= 0) & (d4 >= d3) & (d5 >= d6), lambda: b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6)))[:, None]),
            ((vb <= 0) & (d2 >= 0) & (d6 <= 0), lambda: a + ac * (d2 / (d2 - d6))[:, None]),
            ((d6 >= 0) & (d5 <= d6), lambda: c),
            ((vc <= 0) & (d1 >= 0) & (d3 <= 0), lambda: a + ab * (d1 / (d1 - d3))[:, None]),
            ((d3 >= 0) & (d4 <= d3), lambda: b),
            ((d1 <= 0) & (d2 <= 0), lambda: a),
        ]
        for mask, point in rules:
            if mask.any():
                q = np.where(mask[:, None], point(), q)
    bad = ~np.isfinite(q).all(1)
    if bad.any():
        corners = tris[bad]
        nearest = np.linalg.norm(corners - points[bad][:, None], axis=2).argmin(1)
        q[bad] = corners[np.arange(len(corners)), nearest]
    return q


def _signed(points, tris, normals):
    """Distance from each point to the nearest triangle, negative behind that face."""
    out = np.full(len(points), np.inf)
    if not len(tris) or not len(points):
        return out
    step = max(1, 200000 // len(tris))
    for start in range(0, len(points), step):
        p = points[start : start + step]
        many = np.repeat(p, len(tris), axis=0)
        gap = (many - _closest(many, np.tile(tris, (len(p), 1, 1)))).reshape(len(p), len(tris), 3)
        dist = np.linalg.norm(gap, axis=2)
        k = dist.argmin(1)
        rows = np.arange(len(p))
        behind = np.einsum("ij,ij->i", gap[rows, k], normals[k]) < 0
        out[start : start + step] = np.where(behind, -dist[rows, k], dist[rows, k])
    return out


def penetration(a, b):
    """Measure a crossing, counting hits on face boundaries. None when the surfaces are clear.

    Returns the count of edge crossings, depth in metres, the deepest point and its owner,
    0 for a and 1 for b. Only crossing edges count. An edge crossing once ends behind the
    face it crosses, and that end's distance to the other mesh is its depth. An edge
    crossing more than once is sampled between crossings, counting points behind their
    nearest face. measured is "edge" when no sample lies inside, and depth is then how far
    crossing edges reach past the planes they cross.
    """
    sides = [_facing(a), _facing(b)]
    (ta, _), (tb, _) = sides
    if not len(ta) or not len(tb):
        return None
    points, reach, found = [], [], ([], [])
    for i, j in _pairs(ta, tb):
        for side, (x, y, rows, others) in enumerate(((ta[i], tb[j], i, j), (tb[j], ta[i], j, i))):
            for pt, hit, edge, t, span in _intersect(x, y, True, 0.0):
                points.append(pt)
                reach.append(span)
                found[side].append((rows[hit], np.full(len(hit), edge), t, others[hit]))
    if not points:
        return None
    points, reach = np.vstack(points), np.concatenate(reach)
    deepest = (0.0, None, None)
    for side in (0, 1):
        if not found[side]:
            continue
        mine, _ = sides[side]
        other, normals = sides[1 - side]
        rows, number, t, crossed = (np.concatenate(z) for z in zip(*found[side]))
        order = np.lexsort((t, number, rows))
        rows, number, t, crossed = rows[order], number[order], t[order], crossed[order]
        key = rows * 3 + number
        fresh = np.r_[True, (key[1:] != key[:-1]) | (t[1:] - t[:-1] > 1e-9)]
        rows, number, t, crossed, key = rows[fresh], number[fresh], t[fresh], crossed[fresh], key[fresh]
        begin = np.r_[True, key[1:] != key[:-1]]
        group = np.cumsum(begin) - 1
        once = np.bincount(group)[group] == 1
        start, end = mine[rows, number], mine[rows, (number + 1) % 3]
        face, facing = other[crossed[once]], normals[crossed[once]]
        lean = [np.einsum("ij,ij->i", q - face[:, 0], facing) for q in (start[once], end[once])]
        tips = np.where((lean[0] <= lean[1])[:, None], start[once], end[once])
        bound = np.linalg.norm(tips - _closest(tips, face), axis=1)
        follow = ~begin[1:]
        width = end[1:][follow] - start[1:][follow]
        middle = start[1:][follow] + width * ((t[1:][follow] + t[:-1][follow]) / 2)[:, None]
        half = np.linalg.norm(width, axis=1) * (t[1:][follow] - t[:-1][follow]) / 2
        candidates, bounds = np.vstack([tips, middle]), np.r_[bound, half]
        between = np.r_[np.zeros(len(tips), bool), np.ones(len(middle), bool)]
        if len(candidates) > CANDIDATES:
            keep = np.argsort(-bounds, kind="stable")[:CANDIDATES]
            candidates, bounds, between = candidates[keep], bounds[keep], between[keep]
        margin = float(bounds.max()) + 1e-9
        low, high = candidates.min(0) - margin, candidates.max(0) + margin
        box = ((other.max(1) >= low) & (other.min(1) <= high)).all(1)
        signed = _signed(candidates, other[box], normals[box])
        depth = np.where(between, np.maximum(-signed, 0), np.abs(signed))
        k = int(depth.argmax())
        if depth[k] > deepest[0]:
            deepest = (float(depth[k]), candidates[k], side)
    if deepest[2] is None:
        k = int(reach.argmax())
        span = max(REACH, float((points.max(0) - points.min(0)).max()))
        deepest, measured = (min(float(reach[k]), span), points[k], None), "edge"
    else:
        measured = "vertex"
    return dict(count=len(points), depth=deepest[0], at=[round(float(v), 4) for v in deepest[1]],
                inside=deepest[2], measured=measured)


def _length(value):
    mm = 1000 * float(value)
    places = 2 if abs(mm) < 1 else 1
    return f"{round(mm, places) + 0.0:.{places}f} mm"


def crossing_text(hit, first=None, second=None):
    """Describe a penetration report in one clause, naming both meshes when given."""
    where = "(" + ", ".join(f"{v:.3f}" for v in hit["at"]) + ")"
    names = f"{first} and {second} " if first and second else ""
    if hit["inside"] is None:
        depth = f"{names}cross with edges {_length(hit['depth'])} past the faces"
    else:
        depth = f"{names}overlap {_length(hit['depth'])}"
    return f"{depth}, {hit['count']} edge crossings, deepest at {where}"


def separate(a, b, frame, label, *, include_edges=False):
    """Require two nonempty meshes and stop on their first crossing, reporting its depth."""
    ta, tb = triangles(a), triangles(b)
    if not len(ta) or not len(tb):
        raise AssertionError(f"frame {frame} {label}: empty mesh")
    if next(_points(ta, tb, include_edges, 0.0), None) is not None:
        hit = penetration(a, b)
        raise AssertionError(f"frame {frame} {label}: " + crossing_text(hit))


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
        if name not in maps:
            raise ValueError(f"no {name} map")
        batches = g.get(maps[name], ())
        if len(batches) < count:
            raise ValueError(f"missing {name} batches")
        return triangles(batches[:count])

    suited = "coat" in pose
    head, band = parts("head", 1), parts("band", 1)
    loops, gap = join_report(head, band, parts("coat", 1) if suited else None)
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
        lines = []
        for k, info in results.items():
            problems = [dict(kind=name, frame=info["worst"][name][1], first=k, second="", value=info["worst"][name][0])
                        for name in ("join", "sole", "duplicates", "zero")
                        if name in info["worst"] and _fails(name, info["worst"][name][0])]
            lines += [_describe(dict(p, start=p["frame"], end=p["frame"], frames=1, worst=p)) for p in problems]
            lines += [f"{k}: {issue[2]}" if len(issue) > 2 else f"frame {issue[0]} {k} costume: {issue[1]}"
                      for issue in info["issues"][:5]]
        if lines:
            raise Clearance("; ".join(lines))
    return results


class Clearance(AssertionError):
    """A visible figure or declared pair fails the shared clearance audit."""


def hands(mesh, maps):
    """Both posed hands of a dressed ensemble figure as vertex blocks, keeping normals.

    maps is the cast design maps or the cast member itself.
    """
    if hasattr(maps, "design"):
        maps = maps.design["maps"]
    found = [v for v in mesh.batches.get(maps["skin"], ()) if len(v) and np.all(v[:, 11] == 5)]
    if len(found) != 2:
        raise ValueError(f"expected two hands in {maps['skin']}, found {len(found)}")
    return found


def _fails(name, value):
    if name == "join":
        return value >= JOIN_LIMIT
    if name == "sole":
        return value < SOLE_LIMIT
    return bool(value)


def _auditable(member):
    design = getattr(member, "design", None)
    maps = design.get("maps") if isinstance(design, dict) else None
    return isinstance(maps, dict) and {"head", "band", "shoes"} <= set(maps)


def _frame(play, f, floor, crossings, include_edges, skip):
    people = {k: play.person(k, f) for k in play.cut[f]["visible"]}
    figures, problems = {}, []
    for k, (pose, mesh) in people.items():
        if k in skip:
            continue
        level = partial(floor, k, f) if callable(floor) else floor
        try:
            report = examine(pose, mesh, play.cast[k].design["maps"], floor=level)
        except ValueError as error:
            problems.append(dict(kind="costume", frame=f, first=k, second="", value=str(error)))
            continue
        figures[k] = {name: float(report[name]) for name in ("sole", "join", "zero", "duplicates")}
        problems += [dict(kind=name, frame=f, first=k, second="", value=value)
                     for name, value in figures[k].items() if _fails(name, value)]
    pairs = []
    for first, left, second, right, *allow in crossings(f, people) if crossings else ():
        first, second, allow = str(first), str(second), float(allow[0]) if allow else 0.0
        pairs.append((first, second, allow))
        ta, tb = triangles(left), triangles(right)
        empty = [name for name, t in ((first, ta), (second, tb)) if not len(t)]
        if empty:
            problems.append(dict(kind="empty", frame=f, first=first, second=second, value=empty[0]))
        elif next(_points(ta, tb, include_edges, 0.0), None) is not None:
            hit = penetration(left, right)
            if hit["depth"] > allow:
                problems.append(dict(kind="crossing", frame=f, first=first, second=second, value=hit["depth"],
                                     hit=hit, allow=allow))
    return dict(frame=f, visible=list(people), figures=figures, problems=problems, pairs=pairs)


_JOB = None


def _chunk(frames):
    return [_frame(*_JOB[:1], f, *_JOB[1:]) for f in frames]


def workers():
    """The CLI resolves the sizing strategy once. Standalone callers keep the original default."""
    if value := os.getenv("CORNER_MESH_WORKERS"):
        return max(1, min(6, int(value)))
    return max(1, min(6, (os.cpu_count() or 1) // 2))


def spans(frames):
    """Frame numbers as [first, last] runs, both ends included."""
    runs = []
    for f in sorted(set(frames)):
        if runs and f == runs[-1][1] + 1:
            runs[-1][1] = f
        else:
            runs.append([f, f])
    return runs


def sweep(play, frames=None, *, floor=0.0, crossings=None, include_edges=False, skip=None, processes=None):
    """Audit every visible figure on every frame, plus each crossing the episode declares.

    crossings(frame, people) yields (name, mesh, name, mesh) with people mapping the
    visible IDs to (pose, Mesh). A fifth item allows a grip that deep in metres, so only
    deeper crossings fail. floor is a height or floor(actor, frame, xyz). skip maps
    actor IDs to the reason their costume is checked elsewhere. Cast members without the
    ensemble maps are skipped and named. Findings never raise here, see require.

    The report's visible and figures hold the frames each actor was on screen and measured,
    declared the frames and allowance of each pair, and floor the height or "function".
    """
    global _JOB
    started = time.monotonic()
    frames = list(range(play.N) if frames is None else frames)
    skip = {str(k): str(v) for k, v in dict(skip or {}).items()}
    for k, member in play.cast.items():
        if k not in skip and not _auditable(member):
            skip[k] = "no ensemble costume maps"
    count = processes or workers()
    size = max(8, -(-len(frames) // (count * 4)))
    chunks = [frames[i : i + size] for i in range(0, len(frames), size)]
    count = min(count, len(chunks))
    if count > 1:
        import movie
        if movie._fallback():
            count = 1
    _JOB = (play, floor, crossings, include_edges, skip)
    try:
        if count > 1 and len(chunks) > 1:
            sys.stdout.flush()
            sys.stderr.flush()
            with multiprocessing.get_context("fork").Pool(count) as pool:
                parts = pool.map(_chunk, chunks)
        else:
            count, parts = 1, [_chunk(chunk) for chunk in chunks]
    finally:
        _JOB = None
    figures, visible, declared, problems, pairs = {}, {}, {}, [], 0
    for row in (row for part in parts for row in part):
        pairs += len(row["pairs"])
        problems += row["problems"]
        for k in row["visible"]:
            visible.setdefault(k, []).append(row["frame"])
        for first, second, allow in row["pairs"]:
            pair = declared.setdefault((first, second), dict(first=first, second=second, on=[], allow=[allow, allow]))
            pair["on"].append(row["frame"])
            pair["allow"] = [min(pair["allow"][0], allow), max(pair["allow"][1], allow)]
        for k, values in row["figures"].items():
            info = figures.setdefault(k, {"frames": 0, "on": [], "worst": {}})
            info["frames"] += 1
            info["on"].append(row["frame"])
            for name, value in values.items():
                worst = info["worst"].get(name)
                if worst is None or (value < worst[0] if name == "sole" else value > worst[0]):
                    info["worst"][name] = [value, row["frame"]]
    for info in (*figures.values(), *declared.values()):
        info["on"] = spans(info["on"])
    if os.getenv("CORNER_RUN_ID"):
        from cornerctl.telemetry import note
        note("mesh", workers=count, frames=len(frames), seconds=round(time.monotonic() - started, 4))
    return dict(frames=len(frames), figures=figures, visible={k: spans(on) for k, on in visible.items()},
                skipped=skip, pairs=pairs, declared=list(declared.values()),
                floor="function" if callable(floor) else float(floor), problems=problems,
                seconds=round(time.monotonic() - started, 2), workers=count)


def _describe(run):
    p, worst = run, run["worst"]
    span = f"frame {p['start']}" if p["start"] == p["end"] else f"frames {p['start']}-{p['end']}"
    at = "" if p["start"] == p["end"] else f", worst at {worst['frame']}"
    kind, who = p["kind"], p["first"]
    if kind == "crossing":
        allowed = f", over the {_length(worst['allow'])} allowed" if worst.get("allow") else ""
        return f"{span}: " + crossing_text(worst["hit"], who, p["second"]) + allowed + at
    if kind == "join":
        return f"{span} {who} costume join: head and collar or cuff and hem open {_length(worst['value'])}{at}"
    if kind == "sole":
        return f"{span} {who} shoes and floor: sole {_length(-worst['value'])} below the floor{at}"
    if kind == "duplicates":
        return f"{span} {who} costume: {int(worst['value'])} duplicate triangles{at}"
    if kind == "zero":
        return f"{span} {who} costume: {int(worst['value'])} zero-area triangles{at}"
    if kind == "empty":
        return f"{span} {who} and {p['second']}: declared mesh {worst['value']} is empty"
    return f"{span} {who} costume: {worst['value']}"


def cases(report):
    """Every problem gathered by kind and by figure or pair, so a flickering contact is one case."""
    groups = {}
    for p in report["problems"]:
        groups.setdefault((p["kind"], p["first"], p["second"]), []).append(p)
    rows = []
    for (kind, first, second), found in groups.items():
        worst = found[0] if kind in ("costume", "empty") else max(found, key=lambda p: abs(p["value"]))
        on = spans(p["frame"] for p in found)
        text = _describe(dict(worst, start=on[0][0], end=on[-1][1], worst=worst))
        if len(on) > 1:
            text += f", in {len(on)} stretches"
        rows.append(dict(kind=kind, first=first, second=second, on=on, worst=worst["frame"],
                         value=worst["value"], allow=worst.get("allow", 0.0), text=text))
    return sorted(rows, key=lambda row: (row["on"][0][0], row["kind"], row["first"], row["second"]))


def findings(report):
    """One line per problem, merging consecutive frames of the same figure or pair."""
    runs = []
    order = sorted(report["problems"], key=lambda p: (p["kind"], p["first"], p["second"], p["frame"]))
    for p in order:
        last = runs[-1] if runs else None
        if last and (last["kind"], last["first"], last["second"]) == (p["kind"], p["first"], p["second"]) \
                and p["frame"] == last["end"] + 1:
            last["end"] = p["frame"]
            last["frames"] += 1
            if p["kind"] not in ("costume", "empty") and abs(p["value"]) > abs(last["worst"]["value"]):
                last["worst"] = p
        else:
            runs.append(dict(p, start=p["frame"], end=p["frame"], frames=1, worst=p))
    return [_describe(run) for run in sorted(runs, key=lambda r: (r["start"], r["kind"], r["first"]))]


def headline(report):
    """A one-line summary for PASS lines and the workprint."""
    worst = [info["worst"] for info in report["figures"].values()]
    join = max((w["join"][0] for w in worst if "join" in w), default=0.0)
    sole = min((w["sole"][0] for w in worst if "sole" in w), default=None)
    figures = sum(info["frames"] for info in report["figures"].values())
    text = f"{figures} figure frames over {report['frames']} frames, {report['pairs']} declared pair checks"
    text += f", widest join {_length(join)}"
    if sole is not None:
        text += f", lowest sole {_length(abs(sole))} {'below' if sole < 0 else 'above'} the floor"
    if report["skipped"]:
        text += ", skipped " + ", ".join(f"{k} ({why})" for k, why in sorted(report["skipped"].items()))
    return text + f", {report['seconds']:.1f} s on {report['workers']} workers"


def summary(report, limit=200):
    """A JSON-safe record of the sweep with at most limit problems."""
    def plain(value):
        if isinstance(value, dict):
            return {str(k): plain(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [plain(v) for v in value]
        if isinstance(value, (np.floating, float)):
            return round(float(value), 7)
        if isinstance(value, (np.integer, int)) and not isinstance(value, bool):
            return int(value)
        return value

    return plain(dict(report, problems=report["problems"][:limit], findings=findings(report),
                      cases=cases(report), headline=headline(report), units="m"))


def require(report, shown=5):
    """Raise Clearance naming the frames, both meshes and the depth of each problem."""
    lines = findings(report)
    if lines:
        more = f"\n... {len(lines) - shown} more" if len(lines) > shown else ""
        count = f"{len(lines)} clearance problem" + ("s" if len(lines) > 1 else "")
        raise Clearance(count + "\n" + "\n".join(lines[:shown]) + more)

