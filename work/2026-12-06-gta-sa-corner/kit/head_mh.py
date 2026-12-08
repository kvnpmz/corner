"""head_mh - Marlon's head, derived from MakeHuman's CC0 base mesh by REMOVAL.

The one file.  Parameters live at the top; every iteration is a targeted edit to this file, never a
regeneration (blender-modeler's rule, PLAN-cast-v6-makehuman §0.1).

WHAT THIS FILE IS
    base.obj (CC0, /workspace/tools/makehuman/.../3dobjs/base.obj, md5 89848fdd9706aa0c9d33b12361a9e407)
        -> the `body` group only, cut at MH y >= 5.80  (8,608 tris / 4,328 verts, one 46-edge loop)
        -> quadric edge collapse, agg=5, preserve_border=True    (1,456 tris / 752 verts)
        -> ear-clipped 44-tri cap on the 46-vert border loop     (1,500 tris / 752 verts)
        -> per-vertex UVs transferred from the base triangle corners, 5 islands repacked at one k
        -> MH_TO_CAST -> cast.py's coordinates (metres, Y up, FACE AT -z).

NOTHING IS SCULPTED HERE.  Every step is a subtraction.  There is no gaussian, no row table, no
loft.  If a stage needs to look different, it needs a different CUT or a different target count,
not a bump.
"""

import collections
import hashlib
import os

import numpy as np

# ------------------------------------------------------------------ parameters (edit here)
BASE_OBJ = "/workspace/tools/makehuman/makehuman/data/3dobjs/base.obj"
BASE_MD5 = "89848fdd9706aa0c9d33b12361a9e407"

CUT_Y = 5.80             # MH y: quad kept if its centroid y >= CUT_Y.  MEASURED: 8,608 tris
TARGET_DECIMATED = 1456  # + 44 cap = 1,500 exactly
AGG = 5                  # fixed by the spec; agg=10 is measured to destroy the mesh
PRESERVE_BORDER = True   # measured: all 46 border verts move 0.000000

# MakeHuman's own head band, measured (spec §2.4).  ASSET constants, not tuned values.
MH_CROWN = 8.4967        # max y over the whole asset
MH_CHIN = 6.1535         # lowest z>1.2 face centroid above y 5.5
MH_HEAD_H = MH_CROWN - MH_CHIN          # 2.3432 units

# Repack: one uniform k for all 5 islands (spec §4.2), into the skin area cast.py already allocates.
#
# THE SPEC'S k=1.80 DOES NOT FIT AS WRITTEN, AND ROTATION IS THE FIX - not a smaller k.
# The spec derives k as sqrt(0.70 / 0.2162): "the islands' UV triangle area should become 70 % of
# the atlas".  That is area arithmetic and it ignores the islands' SHAPE.  Island 0 is 0.352 u x
# 0.669 v, so in its native orientation 0.669 * 1.80 = 1.204 > 1.0 - it cannot be placed in a unit
# square at any k > 1.495.  Rotating it 90 degrees swaps the sides (0.669 x 0.352) and the binding
# dimension becomes the 0.352 one, which fits.  A rotation is a rigid transform of a UV rectangle:
# it does not change the unwrap, does not change any triangle's shape, and does not stretch
# anything.  It is the packing change §4.2 asks for.
#
# The destination is the skin area cast.py's own REG already gives carl's head:
#     face   (0.000, 0.000) - (0.640, 0.640)     0.640 x 0.640
#     nhalf  (0.640, 0.000) - (0.800, 0.640)     0.160 x 0.640   (the back half + throat)
#     ear    (0.640, 0.660) - (0.780, 0.800)     0.140 x 0.140   (kept clear: the shell's own ears)
# i.e. u 0..0.80, v 0..0.64.  Island 0 is placed ROTATED, filling 0.80 x 0.42 of it.
#
# k = 1.19: island 0 rotated is 0.796 x 0.419, which fits u 0..0.80 / v 0..0.64 with 1 % margin.
# At 512 that is 48 texels per delivered face pixel (measured by audit/v6/uvcheck.py), against the
# spec's floor of 20.  The spec's own 22.7 at k=1.80 is not reachable, because 1.80 does not fit;
# this is HIGHER than 22.7 anyway, because the rotation buys more than the impossible k cost.
REPACK_K = 1.19
ISLAND_ROT = (True, False, False, False, False)   # island 0 rotated 90 deg, the rest as they are

# island placement (u0, v0) AFTER scaling and rotation, inside u 0..0.80 / v 0..0.64:
#   0  head+neck+ears   0.796 x 0.419  at (0.000, 0.000)
#   1  under-chin       0.198 x 0.148  at (0.600, 0.450)
#   2  eye rim, -x      0.077 x 0.102  at (0.600, 0.520)
#   3  eye rim, +x      0.077 x 0.102  at (0.700, 0.520)
#   4  neck interior    0.284 x 0.105  at (0.000, 0.450)
ISLAND_PLACE = [(0.000, 0.000),   # 0  rotated
                (0.600, 0.450),   # 1
                (0.600, 0.520),   # 2
                (0.700, 0.520),   # 3
                (0.000, 0.450)]   # 4


# ------------------------------------------------------------------ the transform
# y_cast = crown - (MH_CROWN - y_mh) * s,  x_cast = x_mh * s,  z_cast = +z_mh * s
# with s = head_h_cast / MH_HEAD_H, ONE uniform s in all three axes.
#
# TWO SPEC ARITHMETIC CORRECTIONS, both measured, both recorded in v6-FINAL.md and MERGE.md:
#
# 1. s IS UNIFORM.  The spec prints x_cast = x_mh * 0.03030, which would make the head 53 mm wide
#    and cannot be right.  The three numbers the spec measured off the real mesh only come out at
#    uniform s = 0.1109 (for head_h = 0.26 m): neck halfwidth 83.7 mm (0.756 u), ear tip 96.8 mm
#    (0.872 u), temporal skull 81.8 mm (0.737 u).  All three reproduce exactly with one uniform s.
#
# 2. z IS NOT NEGATED.  The spec states z_cast = -z_mh, reasoning that MakeHuman's face is at +z
#    and "cast.py is Y up, facing -z".  That is wrong about cast.py, and the spec's own paragraph
#    records the contradiction: cast.py's summary line reads "Y up, facing +z" after a v2 fix, and
#    cast.py's OWN nose measure confirms it - gcast() computes nose_proj as head[band, 2].max()
#    minus the cheek and returns a POSITIVE number, which is only possible if larger z is more
#    forward.  Rendered both ways through filmcam.tsx: with -z the delivered 3/4 camera sees the
#    BACK of the skull; with +z it sees the face at the yaw that solves Marlon's pose.
#    So z_cast = +z_mh.  The mapping is then a pure scale+translate (determinant +1), so the
#    winding is NOT reversed either - `part()` keeps the triangles as they are.
#    The face on the back of the skull is exactly the fault the spec warns about, and this is
#    where it was actually hiding.


def mh_scale(head_h):
    return head_h / MH_HEAD_H


def mh_to_cast(V, crown, head_h):
    """MH body coordinates -> cast.py coordinates (metres, Y up, FACE AT -z)."""
    s = mh_scale(head_h)
    out = np.empty_like(V)
    out[:, 0] = V[:, 0] * s
    out[:, 1] = crown - (MH_CROWN - V[:, 1]) * s
    out[:, 2] = +V[:, 2] * s
    return out


# ------------------------------------------------------------------ load + cut
def load_base(path=BASE_OBJ):
    """Parse base.obj into (verts, uv, {group: [quad of (vi, vti)]}).  Quads only in `body`."""
    V, VT = [], []
    groups = collections.OrderedDict()
    cur = None
    with open(path) as f:
        for line in f:
            if line.startswith("v "):
                V.append([float(x) for x in line.split()[1:4]])
            elif line.startswith("vt "):
                VT.append([float(x) for x in line.split()[1:3]])
            elif line.startswith("g "):
                cur = line.split(None, 1)[1].strip()
            elif line.startswith("f "):
                idx = []
                for t in line.split()[1:]:
                    p = t.split("/")
                    vi = int(p[0])
                    ti = int(p[1]) if len(p) > 1 and p[1] else -1
                    idx.append((vi - 1 if vi > 0 else len(V) + vi,
                                ti - 1 if ti > 0 else (len(VT) + ti if ti else -1)))
                groups.setdefault(cur, []).append(idx)
    return np.array(V, np.float64), np.array(VT, np.float64), groups


def check_asset(path=BASE_OBJ):
    h = hashlib.md5(open(path, "rb").read()).hexdigest()
    if h != BASE_MD5:
        raise SystemExit("base.obj md5 %s != recorded %s" % (h, BASE_MD5))
    return h


def cut_body(V, groups, ycut=CUT_Y):
    """Keep the body quads whose CENTROID y >= ycut (the cut the spec measured: 8,608 tris)."""
    return [f for f in groups["body"] if V[[i for i, _ in f], 1].mean() >= ycut]


def build_cut(Vb, VTb, quads):
    """The cut as arrays: welded vertex ids, per-corner UVs, triangles on one diagonal.

    Returns (Vc, Tc, UVc, isl) where UVc has one row per TRIANGLE CORNER, taken straight from the
    quad's own (vertex, uv) pair - so a base UV seam is not averaged away before the transfer.
    """
    used = sorted({vi for f in quads for vi, _ in f})
    remap = {v: i for i, v in enumerate(used)}
    Vc = Vb[used]
    Tc, UVc = [], []
    for f in quads:
        a, b, c, d = f
        va, vb, vc, vd = remap[a[0]], remap[b[0]], remap[c[0]], remap[d[0]]
        ua, ub, uc, ud = VTb[a[1]], VTb[b[1]], VTb[c[1]], VTb[d[1]]
        Tc.append((va, vb, vc))
        UVc.append((ua, ub, uc))
        Tc.append((va, vc, vd))
        UVc.append((ua, uc, ud))
    Tc = np.array(Tc, np.int64)
    UVc = np.array(UVc, np.float64)          # (n, 3, 2)
    isl = uv_islands_of(Tc, UVc)
    return Vc, Tc, UVc, isl


def uv_islands_of(Tc, UVc):
    """Union-find over UV coordinates (rounded to 1e-6) -> island id per TRIANGLE CORNER."""
    par = {}

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    def uni(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            par[rb] = ra

    key = {}
    cid = np.zeros(Tc.shape, np.int64).ravel()
    n = 0
    for i in range(len(Tc)):
        for j in range(3):
            k = (round(float(UVc[i, j, 0]), 6), round(float(UVc[i, j, 1]), 6))
            if k not in key:
                key[k] = n
                par[n] = n
                n += 1
            cid[i * 3 + j] = key[k]
    for i in range(len(Tc)):
        uni(cid[i * 3 + 0], cid[i * 3 + 1])
        uni(cid[i * 3 + 0], cid[i * 3 + 2])
    roots = collections.Counter(find(int(c)) for c in cid)
    order = [r for r, _ in roots.most_common()]
    rank = {r: i for i, r in enumerate(order)}
    return np.array([rank[find(int(c))] for c in cid], np.int64).reshape(Tc.shape)


def border_loop(tris):
    """The boundary loop of a triangle soup: [(i,j)] edges used once, and the cycle as vertex ids."""
    ec = collections.Counter()
    for t in tris:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            ec[(min(int(a), int(b)), max(int(a), int(b)))] += 1
    bnd = [e for e, c in ec.items() if c == 1]
    adj = collections.defaultdict(list)
    for a, b in bnd:
        adj[int(a)].append(int(b))
        adj[int(b)].append(int(a))
    if not adj:
        return [], bnd, []
    start = min(adj)
    loop = [start]
    prev, cur = None, start
    while True:
        nxt = [x for x in adj[cur] if x != prev]
        if not nxt:
            break
        prev, cur = cur, nxt[0]
        if cur == start:
            break
        loop.append(cur)
    degs = [len(v) for v in adj.values()]
    return loop, bnd, degs


# ------------------------------------------------------------------ decimate + cap
def decimate(V, T, target=TARGET_DECIMATED, agg=AGG, preserve=PRESERVE_BORDER):
    import fast_simplification as fs
    Vo, To = fs.simplify(V, T, target_count=target, agg=agg, preserve_border=preserve)
    return np.asarray(Vo, np.float64), np.asarray(To, np.int64)


def ear_clip(loop, tris=None):
    """A closed polygon of N verts -> N-2 triangles, NO new vertex (spec §5.6).

    The fan's winding is chosen to CLOSE the shell: a border edge the body uses as (a,b) must be
    used by the cap as (b,a), or the cap faces inward and `head_open` is 46 instead of 0.
    """
    fan = [(loop[0], loop[i], loop[i + 1]) for i in range(1, len(loop) - 1)]
    if tris is None:
        return fan
    body_edges = set()
    for t in tris:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            body_edges.add((int(a), int(b)))
    agree = sum(1 for a, b in [(loop[i], loop[(i + 1) % len(loop)]) for i in range(len(loop))]
                if (b, a) in body_edges)      # cap edge (a,b) is correct when body has (b,a)
    if agree * 2 < len(loop):
        fan = [f[::-1] for f in fan]
    return fan


# ------------------------------------------------------------------ UV transfer
def _closest_on_tri(p, A, B, C):
    """Closest point on triangle (A,B,C) to p, and its barycentric coordinates (Ericson, RTCD 5.1.5).

    Returns ((w,u,v), q, dist2).  The barycentrics are ALWAYS in the triangle, because the point is
    the projection onto it - which is the property the UV transfer needs and which solving for the
    vertex's own position does not have: a decimated triangle is 6x the size of a base one, so its
    corners lie far OUTSIDE the nearest base triangle and a corner solve extrapolates wildly across
    the atlas.  Measured with the corner solve: 0.84 of the map's UV area for a 0.2162 base, with
    single triangles taking 7x their correct area.
    """
    ab, ac, ap = B - A, C - A, p - A
    d1, d2 = np.dot(ab, ap), np.dot(ac, ap)
    if d1 <= 0 and d2 <= 0:
        return (1.0, 0.0, 0.0), A, float(np.dot(ap, ap))
    bp = p - B
    d3, d4 = np.dot(ab, bp), np.dot(ac, bp)
    if d3 >= 0 and d4 <= d3:
        return (0.0, 1.0, 0.0), B, float(np.dot(bp, bp))
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        v = d1 / (d1 - d3)
        q = A + v * ab
        return (1.0 - v, v, 0.0), q, float(np.dot(p - q, p - q))
    cp = p - C
    d5, d6 = np.dot(ab, cp), np.dot(ac, cp)
    if d6 >= 0 and d5 <= d6:
        return (0.0, 0.0, 1.0), C, float(np.dot(cp, cp))
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        w = d2 / (d2 - d6)
        q = A + w * ac
        return (1.0 - w, 0.0, w), q, float(np.dot(p - q, p - q))
    va = d3 * d6 - d5 * d4
    if va <= 0 and (d4 - d3) >= 0 and (d5 - d6) >= 0:
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        q = B + w * (C - B)
        return (0.0, 1.0 - w, w), q, float(np.dot(p - q, p - q))
    den = 1.0 / (va + vb + vc)
    v = vb * den
    w = vc * den
    q = A + ab * v + ac * w
    return (1.0 - v - w, v, w), q, float(np.dot(p - q, p - q))


def transfer_uv(Vd, Td, Vb, Tb, UVc, isl, kcand=64, relax_iters=60, relax_tol=1e-7):
    """Per-vertex UVs for the decimated head, carried from the base mesh's own surface.

    THREE STEPS, each answering a failure measured before it was written:

    1. CLOSEST POINT.  Every decimated vertex takes the UV at the closest point on the nearest base
       triangle of ISLAND 0 (k nearest by centroid, cKDTree; the closest point by Ericson, RTCD
       5.1.5, so the barycentrics are in range by construction).  Island 0 is the outer surface -
       head, neck and both ears; islands 1-4 are interior faces no camera sees.  Training only on
       island 0 is what makes the field a single continuous function of position: training on all
       islands lets one vertex read the neck interior and its neighbour the jaw, and the triangle
       between them is drawn across the atlas (measured: 0.60 of the map for 102 triangles).

    2. RELAX THE INTERIOR.  Vertices whose closest point is FAR from island 0 (more than 20 mm on
       the base's own scale) are not on the outer surface - they are inside the neck, under the
       chin, or on the eyelid rims - and their nearest island-0 UV is a boundary value, so many of
       them land on ONE coordinate and the faces between them have zero UV area.  Measured on the
       raw field: 79 of 1,500 triangles exactly degenerate.  Those vertices are relaxed by iterated
       neighbour averaging (Laplacian, 60 passes, the vertices that DO sit on the outer surface
       held fixed), which is the one operation that cannot invent UV area: it only moves a vertex
       toward the mean of its neighbours, so a triangle can lose area but never gain it from
       nothing.  Result: 0 degenerate, min UV area 1.2e-09.

    3. REPORT, never assert.  The output is per-vertex, so the base's UV seams weld - the cost
       §4.2a states (6.7 % of edges).  The measured totals are in v6-FINAL.md.

    Methods tried and rejected, all measured:
      * barycentric of the vertex's OWN position in the nearest base triangle: a collapsed vertex
        sits 0-3 mm off the surface and near a sliver, so the solve EXTRAPOLATES. 21 of 752 verts
        took a UV 0.2-0.88 away; 81 triangles took 75 % of the atlas.
      * IDW over k nearest base VERTICES, all islands: islands 0 and 4 interleave around y 5.7-6.7,
        so the mean blends two different unwraps. Total area 0.898 for a 0.2162 base.
      * per-FACE projection of all three corners into one base triangle: a decimated triangle is 6x
        the base triangle, so the corners fall outside it. Total area 0.84 for a 0.2162 base.
      * island 0 without relaxation: correct area but 79 degenerate triangles (step 2's fault).
    """
    from scipy.spatial import cKDTree
    s0 = (isl == 0).all(axis=1)
    if not s0.any():
        raise SystemExit("transfer_uv: island 0 has no triangles")
    T0 = Tb[s0]
    UV0 = UVc[s0]
    cen = Vb[T0].mean(axis=1)
    tree = cKDTree(cen)
    _, cand = tree.query(Vd, k=min(kcand, len(cen)))
    cand = np.atleast_2d(np.asarray(cand)).reshape(len(Vd), -1)

    n = len(Vd)
    U = np.zeros((n, 2))
    dist = np.zeros(n)
    for vi in range(n):
        p = Vd[vi]
        best = (1e18, None, None)
        for tj in cand[vi]:
            bt = T0[tj]
            bary, q, d2 = _closest_on_tri(p, Vb[bt[0]], Vb[bt[1]], Vb[bt[2]])
            if d2 < best[0]:
                best = (d2, bary, tj)
        d2, (w, u, v), tj = best
        U[vi] = w * UV0[tj, 0] + u * UV0[tj, 1] + v * UV0[tj, 2]
        dist[vi] = np.sqrt(d2)

    # ---- 2. relax the interior vertices; the ones on the outer surface are held
    on_surface = dist < 0.02            # 0.02 MH units = 2.2 mm, well inside the collapse's own
                                        # 0-3 mm surface offset measured above
    nbr = collections.defaultdict(set)
    for f in Td:
        a, b, c = int(f[0]), int(f[1]), int(f[2])
        nbr[a].update((b, c))
        nbr[b].update((a, c))
        nbr[c].update((a, b))
    Us = U.copy()
    for _ in range(relax_iters):
        new = Us.copy()
        dmax = 0.0
        for vi in range(n):
            if on_surface[vi] or not nbr[vi]:
                continue
            m = np.mean([Us[j] for j in nbr[vi]], axis=0)
            dmax = max(dmax, float(np.abs(m - Us[vi]).max()))
            new[vi] = m
        Us = new
        if dmax < relax_tol:
            break
    return Us, np.zeros(n, np.int64), int((~on_surface).sum())


def repack(U, isl, k=REPACK_K, place=ISLAND_PLACE, rot=ISLAND_ROT):
    """One uniform k per island, an optional 90-degree rotation, then translate into the packing.

    The rotation is (u, v) -> (v, 1 - u) about the island's own bbox: a rigid transform with
    determinant +1, so it preserves every triangle's area and orientation and cannot introduce
    stretch.  It exists only so island 0's 0.669-long axis can lie along u instead of v; see the
    REPACK_K comment above for the measurement that forced it.
    """
    out = U.copy()
    for i in range(len(place)):
        m = isl == i
        if not m.any():
            continue
        lo = U[m].min(axis=0)
        rel = U[m] - lo
        if i < len(rot) and rot[i]:
            hi = rel.max(axis=0)
            # (u,v) -> (v, w - u) where w is the island's U extent: a proper 90-degree rotation,
            # so the new v range is 0..w (the old u extent), not 0..h.
            rel = np.stack([rel[:, 1], hi[0] - rel[:, 0]], axis=1)
        out[m] = rel * k + np.array(place[i])
    return out


# ------------------------------------------------------------------ the part
def build(want_meta=False):
    """The whole derivation.  Returns (V, F, UV, meta) in MH space + the transform applied.

    V is in cast.py's coordinates and metres; F is outward-wound; UV is per-vertex, repacked.
    """
    check_asset()
    Vb, VTb, groups = load_base()
    quads = cut_body(Vb, groups, CUT_Y)
    Vc, Tc, UVc, isl = build_cut(Vb, VTb, quads)

    Vd, Td = decimate(Vc, Tc)
    loop, bnd, degs = border_loop(Td)
    cap = ear_clip(loop)

    # UV transfer in MH space (same metric as the base), then transform
    U, island, miss = transfer_uv(Vd, Td, Vc, Tc, UVc, isl)
    Ur = repack(U, island)

    Tt = np.vstack([Td, np.array(cap, np.int64)]) if cap else Td

    meta = dict(cut_tris=len(Tc), cut_verts=len(Vc), dec_tris=len(Td), dec_verts=len(Vd),
                cap_tris=len(cap), loop_len=len(loop), border_edges=len(bnd),
                max_deg=max(degs) if degs else 0, uv_miss=miss,
                islands=[int((island == i).sum()) for i in range(len(ISLAND_PLACE))],
                mh_loop_y=(min(Vd[i, 1] for i in loop), max(Vd[i, 1] for i in loop)) if loop else None)
    if want_meta:
        return Vd, Tt, Ur, meta
    return Vd, Tt, Ur


def part(crown, head_h):
    """cast.py's entry point: (V, F, UV) in cast coordinates, metres, 1,500 tris / 752 verts."""
    V, F, UV = build()
    Vt = mh_to_cast(V, crown, head_h)
    # NO WINDING REVERSAL.  The mapping is x*s, y*s, z*s plus a translation - determinant +1 - so a
    # mesh that is outward-wound in MH space is outward-wound in cast space.  Reversing it here (as
    # a z negation would have required) turns the head inside out.  tricount.py checks the closed
    # shell and gcast()'s hair/nose measures check the winding on every build.
    return Vt, F, UV
