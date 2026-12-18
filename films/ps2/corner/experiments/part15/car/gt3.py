"""Hand-built 992 GT3 RS style hero car for Part 15.

Every vertex is generated here from our own code and the reference photograph.
Units: metres, Y up, +Z is the front of the car, +X is the car's left.
All shape choices live in the tables at the top.  `make()` returns a model.Mesh
whose faces are already split into material batches by tag (see TAG).
"""

from collections import defaultdict
from math import cos, radians, sin, sqrt

import numpy as np

from model import A, O, Mesh, normals, ry, rx, rz, tri

# --------------------------------------------------------------------------------------------
# Material tags and their map batches.  `car/look.glsl` paints these tags.
# --------------------------------------------------------------------------------------------
TAG = dict(
    paint=20, glass=21, trim=22, tire=23, rim=24, caliper=25, lens=26, tail=27,
    chrome=28, amber=29, disc=30, cavity=31, lamp=32, script=33, badge=34, under=35,
)
TEX = dict(
    paint="plaster", glass="flat", trim="grain", tire="grain", rim="metal", caliper="grain",
    lens="flat", tail="flat", chrome="metal", amber="flat", disc="metal", cavity="flat",
    lamp="flat", script="flat", badge="flat", under="flat",
)
COL = dict(
    paint="14b2d4", glass="101b26", trim="14181d", tire="111214", rim="15181d", caliper="f2b51c",
    lens="cfe4ee", tail="ff2a1c", chrome="aeb6bd", amber="f08a1e", disc="71787f", cavity="07080b",
    lamp="fff2d2", script="10151c", badge="d7a437", under="0b0c0e",
)

# --------------------------------------------------------------------------------------------
# Size and station tables, z ascending from tail (-2.285) to nose (+2.285).
# --------------------------------------------------------------------------------------------
HALF = 2.285
AXLE_F = 1.355
AXLE_R = -1.102
R_F, R_R = 0.360, 0.375
W_F, W_R = 0.275, 0.315
WHEELS = ((AXLE_F, R_F, W_F), (AXLE_R, R_R, W_R))
ARCH = 0.050     # painted arch opening beyond the tyre radius
WELL = 0.34      # depth the body side is pulled inboard inside the arch

# -- Tables written tail to nose, z ascending -------------------------------------------------
# Hull centreline: ducktail, engine deck, low shelf the cabin sits on, hood centre, nose.
# The greenhouse is a separate canopy shell (CAB) placed on top of this hull.
YCH = [
    (-2.285, 0.985), (-2.24, 0.992), (-2.16, 0.955), (-2.05, 0.935), (-1.90, 0.945),
    (-1.70, 0.960), (-1.60, 0.968), (-1.50, 0.978), (-1.35, 0.982), (-1.10, 0.986),
    (-0.88, 0.977), (-0.66, 0.952), (-0.45, 0.920), (-0.20, 0.888), (0.05, 0.868),
    (0.30, 0.856), (0.55, 0.852), (0.64, 0.856), (0.80, 0.856), (1.00, 0.834),
    (1.20, 0.804), (1.50, 0.772), (1.80, 0.740), (2.02, 0.714), (2.14, 0.692),
    (2.22, 0.664), (2.285, 0.618),
]
# Outer shoulder edge at the beltline.  Rises into the rear haunch.
YB = [
    (-2.285, 0.920), (-2.24, 0.928), (-2.16, 0.935), (-2.02, 0.948), (-1.88, 0.965),
    (-1.60, 0.988), (-1.35, 1.000), (-1.10, 1.004), (-0.88, 0.995), (-0.66, 0.972),
    (-0.45, 0.938), (-0.20, 0.906), (0.05, 0.885), (0.30, 0.872), (0.55, 0.864),
    (0.80, 0.856), (1.05, 0.844), (1.355, 0.836), (1.60, 0.820), (1.85, 0.792),
    (2.05, 0.750), (2.18, 0.680), (2.25, 0.614), (2.285, 0.564),
]
# Half width at the widest point of the body section: waisted at the doors, wide hips.
W = [
    (-2.285, 0.760), (-2.24, 0.820), (-2.16, 0.865), (-2.04, 0.905), (-1.90, 0.935),
    (-1.60, 0.958), (-1.35, 0.965), (-1.10, 0.958), (-0.90, 0.935), (-0.65, 0.905),
    (-0.40, 0.880), (-0.15, 0.866), (0.20, 0.862), (0.55, 0.875), (0.85, 0.895),
    (1.15, 0.925), (1.40, 0.945), (1.70, 0.930), (1.95, 0.900), (2.08, 0.875),
    (2.18, 0.855), (2.25, 0.835), (2.285, 0.800),
]
# Underbody floor line.
FLOOR = [
    (-2.285, 0.360), (-2.10, 0.285), (-1.70, 0.205), (-1.10, 0.135),
    (0.00, 0.118), (1.35, 0.116), (1.80, 0.118), (2.10, 0.125), (2.285, 0.135),
]
# Canopy top line: fastback foot, rear glass, roof, header, windshield, cowl, front foot.
CAB = [
    (-1.34, 0.975), (-1.30, 1.002), (-1.20, 1.048), (-1.08, 1.104), (-0.94, 1.162),
    (-0.82, 1.212), (-0.70, 1.254), (-0.58, 1.288), (-0.50, 1.303), (-0.40, 1.316),
    (-0.28, 1.322), (-0.14, 1.324), (0.00, 1.320), (0.12, 1.308), (0.20, 1.293),
    (0.26, 1.272), (0.30, 1.248), (0.38, 1.197), (0.48, 1.131), (0.58, 1.066),
    (0.68, 1.000), (0.76, 0.948), (0.82, 0.905), (0.88, 0.875), (0.94, 0.842),
    (0.99, 0.812),
]


def _pchip(x, y, xq):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    h = np.diff(x)
    d = np.diff(y) / h
    m = np.zeros_like(y)
    w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    m[1:-1] = np.where(
        d[:-1] * d[1:] > 0,
        3.0 * (h[1:] + h[:-1]) / (w1 / (d[:-1] + 1e-12) + w2 / (d[1:] + 1e-12)),
        0.0,
    )
    m[0], m[-1] = d[0], d[-1]
    xq = np.atleast_1d(np.asarray(xq, float))
    i = np.clip(np.searchsorted(x, xq, side="right") - 1, 0, len(x) - 2)
    t = (xq - x[i]) / h[i]
    t2, t3 = t * t, t ** 3
    return (
        (2 * t3 - 3 * t2 + 1) * y[i]
        + (t3 - 2 * t2 + t) * h[i] * m[i]
        + (-2 * t3 + 3 * t2) * y[i + 1]
        + (t3 - t2) * h[i] * m[i + 1]
    )


def _table(keys):
    keys = sorted(keys)
    return np.array([a for a, _ in keys], float), np.array([b for _, b in keys], float)


_T = {name: _table(keys) for name, keys in dict(yc=YCH, yb=YB, w=W, floor=FLOOR, cab=CAB).items()}


def _at(name, z):
    xs, vs = _T[name]
    return float(_pchip(xs, vs, np.atleast_1d(np.asarray(z, float)))[0])


# --------------------------------------------------------------------------------------------
# Body surface, metres.  `s` runs from the centreline (0) to the shoulder edge (1, signed).
# --------------------------------------------------------------------------------------------
S = np.array([0.00, 0.12, 0.24, 0.36, 0.48, 0.60, 0.70, 0.76, 0.82, 0.88, 0.93, 0.97, 1.00])
V = np.array([0.12, 0.26, 0.42, 0.58, 0.74, 0.88, 1.00])

Z_EXTRA = [
    -2.285, -2.23, -2.15, -2.02, -1.85, -1.70, -1.62, -1.55, -1.50, -1.45, -1.30, -1.20,
    -1.102, -0.95, -0.86, -0.78, -0.66, -0.50, -0.46, -0.385, -0.335, -0.20, 0.00, 0.06,
    0.20, 0.42, 0.54, 0.64, 0.80, 1.00, 1.15, 1.28, 1.355, 1.45, 1.50, 1.62, 1.70, 1.75,
    1.90, 2.05, 2.10, 2.20, 2.26,
]
Z_S = np.unique(np.round(np.concatenate([np.linspace(-HALF, HALF, 37), Z_EXTRA]), 4))

# Canopy shell: arch cross sections spanning the full greenhouse.
S_C = np.array([0.00, 0.08, 0.16, 0.24, 0.32, 0.40, 0.48, 0.56, 0.60, 0.64,
                0.70, 0.76, 0.82, 0.88, 0.92, 0.96, 1.00])
CAB_Z = np.unique(np.round(np.concatenate([
    np.linspace(-1.34, 0.99, 31), [-1.14, -0.58, -0.26, -0.21, 0.20, 0.26, 0.285, 0.82],
]), 4))


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _pod(z):
    """Fender barrel lift over the hull top: the front fender tubes and rear haunches."""
    front = 0.095 * np.exp(-((z - 1.45) / 0.58) ** 2) * _ss(0.50, 0.80, z)
    rear = 0.085 * np.exp(-((z + 1.55) / 0.42) ** 2)
    return front + rear


def _bell(a):
    """Fender crest profile across the top: zero at the centre and at the shoulder edge."""
    return np.exp(-((a - 0.80) / 0.24) ** 2) * _ss(0.0, 0.30, a) * (1.0 - _ss(0.97, 1.0, a))


def _top_y(z, s):
    a = abs(s)
    yc, yb = _at("yc", z), _at("yb", z)
    base = yc + (yb - yc) * a ** 2.0
    return base + float(_pod(z)) * float(_bell(a))


def _shoulder_y(z):
    return float(_top_y(z, 1.0))


def _top_p(z, s):
    return np.array([s * _at("w", z), float(_top_y(z, s)), float(z)])


def _top_n(z, s):
    e = 0.008
    dz = _top_p(z + e, s) - _top_p(z - e, s)
    ds = _top_p(z, s + e) - _top_p(z, s - e)
    n = np.cross(ds, dz)
    if n[1] < 0:
        n = -n
    return n / (np.linalg.norm(n) + 1e-12)


def _side_factor(v):
    v = np.clip(v, 0.0, 1.0)
    return 0.985 + 0.022 * np.sin(np.pi * v ** 0.9) - 0.145 * v ** 2.5


def _side_x(z, y):
    """Half width of the body side wall at height y, before wheel-well recess."""
    w, yb, fl = _at("w", z), _shoulder_y(z), _at("floor", z)
    v = np.clip((yb - y) / max(yb - fl, 1e-6), 0.0, 1.0)
    return w * float(_side_factor(v))


def _well(x, z, y):
    """Pull the body side inboard inside each wheel arch to form the wheel well."""
    for zc, R, _w in WHEELS:
        r = float(np.hypot(z - zc, y - R))
        ra = R + ARCH
        f = 1.0 - float(_ss(ra - 0.055, ra + 0.005, r))
        if f > 0.0:
            x -= WELL * f
    return x


def _ring(z):
    w, yb, fl = _at("w", z), _shoulder_y(z), _at("floor", z)
    pts = [[0.0, float(_top_y(z, 0.0)), z]]
    for s in S[1:]:
        pts.append([float(s * w), float(_top_y(z, s)), z])
    side = []
    for v in V:
        y = yb + (fl - yb) * v
        side.append([float(_well(w * float(_side_factor(v)), z, y)), y, z])
    pts += side
    xf = float(w * _side_factor(1.0))
    pts += [[xf * 0.62, fl - 0.020, z], [xf * 0.28, fl - 0.028, z], [0.0, fl - 0.030, z]]
    pts += [[-xf * 0.28, fl - 0.028, z], [-xf * 0.62, fl - 0.020, z]]
    pts += [[-p[0], p[1], p[2]] for p in side[::-1]]
    for s in S[:0:-1]:
        pts.append([float(-s * w), float(_top_y(z, s)), z])
    return np.array(pts, float)


def _cab_pt(z, s):
    """Point on the canopy arch at station z, with s in [-1, 1] around the arch."""
    a = abs(s)
    b = _cab_base(z)
    h = max(float(_at("cab", z)) - b, 0.004)
    y = b + h * (1.0 - a ** 4.0)
    return np.array([s * _cab_x(z), y, z])


def _cab_x(z):
    return 0.97 * float(_at("w", z))


def _cab_base(z):
    return float(_at("yb", z)) - 0.045


def _cab_mat(z, s):
    """Paint or trim for a canopy face; glass panes and their seals are separate sheets on top."""
    a = abs(s)
    if z >= 0.79:
        return "trim"
    if z >= 0.285:
        return "paint"
    if z >= 0.26:
        return "trim"
    if a < 0.60:
        return "paint"
    if a < 0.64:
        return "trim"
    if a > 0.92:
        return "trim"
    if -0.26 <= z <= -0.21:
        return "trim"
    return "paint"


def _cab_n(z, s):
    """Outward normal of the canopy arch at (z, s)."""
    e = 0.006
    ds = _cab_pt(z, min(s + e, 1.0)) - _cab_pt(z, max(s - e, -1.0))
    dz = _cab_pt(z + e, s) - _cab_pt(z - e, s)
    n = np.cross(ds, dz)
    out = np.array([s * _cab_x(z) * 0.3, 0.7, 0.0])
    if n @ out < 0.0:
        n = -n
    return n / (np.linalg.norm(n) + 1e-12)


def _cab_off(z, s, lift):
    return _cab_pt(z, s) + _cab_n(z, s) * lift


def _wind_edge(z):
    return 0.62 + 0.24 * float(_ss(0.26, 0.82, z))


def _rear_edge(z):
    t = min(max((-0.58 - z) / 0.56, 0.0), 1.0)
    return 0.60 - 0.30 * t


def _quarter_rear(a):
    return -0.42 - 0.34 * ((a - 0.64) / 0.29)


def _door_front(a):
    return 0.26 + 0.46 * ((a - 0.64) / 0.29)


def _screen(m, z0, z1, rc, edge_fn, lift, mat, grow=0.0, nu=16, nv=21, soft=0.72):
    """Windscreen or rear screen sheet with rounded corners, edge_fn(z) is the half-width share."""
    g, nn = [], []
    for u in np.linspace(0.0, 1.0, nu):
        row, nrow = [], []
        for v in np.linspace(-1.0, 1.0, nv):
            t = min(max((abs(v) - 0.90) / 0.10, 0.0), 1.0)
            c = 1.0 - sqrt(max(0.0, 1.0 - t * t))
            za = z0 + rc * c
            zb = z1 - rc * c
            z = za + (zb - za) * u
            a = min(edge_fn(z) + grow, 0.995)
            s = v * a
            row.append(_cab_off(z, s, lift))
            nrow.append(_cab_n(z, s))
        g.append(row)
        nn.append(nrow)
    _sheet(m, g, mat, soft=soft, uvscale=0.0, nn=nn)


def _side_win(m, side, zr_fn, zf_fn, lift, mat, grow_a=0.0, grow_z=0.0, nu=16, nv=13, rc=0.035, soft=0.72):
    """Side glass pane between a0..a1 with rounded corners; zr_fn/zf_fn give the rear/front edge."""
    g, nn = [], []
    for v in np.linspace(0.0, 1.0, nv):
        c = 1.0 - sqrt(max(0.0, 1.0 - (2.0 * v - 1.0) ** 2))
        a = 0.64 - grow_a + (0.29 + 2.0 * grow_a) * v
        zf = zf_fn(a) + rc * c + grow_z
        zr = zr_fn(a) + rc * c - grow_z
        row, nrow = [], []
        for u in np.linspace(0.0, 1.0, nu):
            z = zr + (zf - zr) * u
            s = side * min(a, 0.995)
            row.append(_cab_off(z, s, lift))
            nrow.append(_cab_n(z, s))
        g.append(row)
        nn.append(nrow)
    _sheet(m, g, mat, soft=soft, uvscale=0.0, nn=nn)


def _cab_glass(m):
    """Glass panes and their rubber seals laid on the canopy: windscreen, rear screen, side windows."""
    # Windscreen: seal then glass.
    _screen(m, 0.262, 0.820, 0.070, _wind_edge, 0.0030, "trim", grow=0.030)
    _screen(m, 0.285, 0.820, 0.050, _wind_edge, 0.0060, "glass")
    # Rear screen.
    _screen(m, -0.545, -1.165, 0.075, _rear_edge, 0.0030, "trim", grow=0.030)
    _screen(m, -0.58, -1.14, 0.055, _rear_edge, 0.0060, "glass")
    for side in (1.0, -1.0):
        # Door window.
        _side_win(m, side, lambda a: -0.21, _door_front, 0.0030, "trim", grow_a=0.025, grow_z=0.030)
        _side_win(m, side, lambda a: -0.21, _door_front, 0.0060, "glass")
        # Rear quarter window, tapering back along the haunch.
        _side_win(m, side, _quarter_rear, lambda a: -0.26, 0.0030, "trim", grow_a=0.025, grow_z=0.030)
        _side_win(m, side, _quarter_rear, lambda a: -0.26, 0.0060, "glass")


def _fan(m, ring, apex, mat, tex=None, soft=0.55):
    ring = np.asarray(ring, float)
    n = len(ring)
    p = np.vstack([ring, np.asarray(apex, float)[None]])
    f = np.array([[j, (j + 1) % n, n] for j in range(n)])
    uv = np.column_stack([p[:, 2] * 0.5, p[:, 1] * 0.7])
    m.mesh(p, f, uv, COL[mat], tex or TEX[mat], soft=soft, spec=TAG[mat])


def _sheet(m, g, mat, soft=0.6, uvscale=1.0, tex=None, nn=None):
    g = np.asarray(g, float)
    r, k, _ = g.shape
    p = g.reshape(-1, 3)
    q = []
    for i in range(r - 1):
        for j in range(k - 1):
            a = i * k + j
            q.append([a, a + 1, a + k + 1, a + k])
    f = tri(np.array(q))
    uv = np.column_stack([p[:, 2] * 0.55 * uvscale + p[:, 0] * 0.2, p[:, 1] * 0.9 * uvscale]) if uvscale else np.zeros((len(p), 2))
    if nn is None:
        m.mesh(p, f, uv, COL[mat], tex or TEX[mat], soft=soft, spec=TAG[mat])
    else:
        m.mesh(p, f, uv, COL[mat], tex or TEX[mat], soft=soft, spec=TAG[mat], n=np.asarray(nn, float).reshape(-1, 3))


def _quad(m, pts, mat, soft=0.3, tex=None):
    pts = np.asarray(pts, float)
    f = np.array([[0, 1, 2], [0, 2, 3]])
    uv = np.zeros((4, 2))
    m.mesh(pts, f, uv, COL[mat], tex or TEX[mat], soft=soft, spec=TAG[mat])


# --------------------------------------------------------------------------------------------
# Body shell
# --------------------------------------------------------------------------------------------
def _round_end(m, ring, sign, cy, steps, apex_dz, mat="paint"):
    z0 = ring[0, 2]
    rings = [ring]
    for dz, fx, fy in steps:
        p = ring.copy()
        p[:, 0] *= fx
        p[:, 1] = cy + (p[:, 1] - cy) * fy
        p[:, 2] = z0 + sign * dz
        rings.append(p)
    m.rings(np.stack(rings), COL[mat], TEX[mat], soft=0.85, spec=TAG[mat])
    _fan(m, rings[-1], [0.0, cy, z0 + sign * apex_dz], mat)


def _body(m):
    rings = np.stack([_ring(z) for z in Z_S])
    nz, nr, _ = rings.shape
    nS, nV = len(S), len(V)
    p = rings.reshape(-1, 3)
    quads, groups = [], defaultdict(list)
    for i in range(nz - 1):
        zm = 0.5 * (Z_S[i] + Z_S[i + 1])
        for j in range(nr):
            k = (j + 1) % nr
            q = [i * nr + j, i * nr + k, (i + 1) * nr + k, (i + 1) * nr + j]
            qi = len(quads)
            quads.append(q)
            if j < nS - 1 or j >= nS + 2 * nV + 5 or j == nS - 1 or j == nS + 2 * nV + 4:
                mat = "paint"
            elif nS + nV - 1 <= j <= nS + nV + 4:
                mat = "under"
            else:
                my = 0.25 * sum(p[v][1] for v in q)
                inwell = any(np.hypot(zm - zc, my - R) < R + 0.022 for zc, R, _w in WHEELS)
                mat = "cavity" if inwell else "paint"
            groups[mat].append(qi)
    quads = np.array(quads)
    faces = tri(quads)
    nv, _ = normals(p, faces)
    uv = np.column_stack([p[:, 2] * 0.55 + p[:, 0] * 0.22, p[:, 1] * 0.95 - p[:, 0] * 0.11])
    for mat, qs in groups.items():
        f = tri(quads[qs])
        m.mesh(p, f, uv, COL[mat], TEX[mat], soft=0.75, spec=TAG[mat], n=nv)

    # End caps: rounded front fascia that leans back toward the hood and a raked tail panel.
    fr = _ring(HALF)
    _round_end(m, fr, 1.0, 0.240, [(0.006, 0.988, 0.996), (0.014, 0.955, 0.985),
                                   (0.023, 0.905, 0.962), (0.032, 0.830, 0.925),
                                   (0.040, 0.750, 0.880)], 0.046)
    rr = _ring(-HALF)
    _round_end(m, rr, -1.0, 0.500, [(0.006, 0.978, 0.990), (0.014, 0.935, 0.972),
                                    (0.024, 0.870, 0.938), (0.034, 0.780, 0.895)], 0.042)


def _cabin(m):
    """Separate canopy shell: windshield, roof and fastback arch lofted over the hull shelf."""
    sn = np.concatenate([-S_C[:0:-1], S_C])
    rings = np.stack([np.stack([_cab_pt(z, s) for s in sn]) for z in CAB_Z])
    nz, nr, _ = rings.shape
    p = rings.reshape(-1, 3)
    quads, groups = [], defaultdict(list)
    for i in range(nz - 1):
        zm = 0.5 * (CAB_Z[i] + CAB_Z[i + 1])
        for j in range(nr - 1):
            q = [i * nr + j, i * nr + j + 1, (i + 1) * nr + j + 1, (i + 1) * nr + j]
            sm = 0.5 * (sn[j] + sn[j + 1])
            groups[_cab_mat(zm, sm)].append(len(quads))
            quads.append(q)
    quads = np.array(quads)
    faces = tri(quads)
    nv, _ = normals(p, faces)
    uv = np.column_stack([p[:, 2] * 0.55 + p[:, 0] * 0.22, p[:, 1] * 0.95 - p[:, 0] * 0.11])
    for mat, qs in groups.items():
        f = tri(quads[qs])
        m.mesh(p, f, uv, COL[mat], TEX[mat], soft=0.65, spec=TAG[mat], n=nv)
    # End caps tucked inside the hull.
    for i, z in enumerate((CAB_Z[0], CAB_Z[-1])):
        apex = [0.0, 0.5 * (float(_at("cab", z)) + _cab_base(z)), z]
        _fan(m, rings[i], apex, "trim", soft=0.5)
    _cab_glass(m)


# --------------------------------------------------------------------------------------------
# Wheels and arches
# --------------------------------------------------------------------------------------------
def _arc_block(m, r0, r1, a0, a1, z0, z1, mat, n=6):
    ang = np.radians(np.linspace(a0, a1, n))
    rings = []
    for a in ang:
        c, s = cos(a), sin(a)
        rings.append([[r0 * c, r0 * s, z0], [r1 * c, r1 * s, z0], [r1 * c, r1 * s, z1], [r0 * c, r0 * s, z1]])
    m.rings(np.array(rings), COL[mat], TEX[mat], soft=0.45, spec=TAG[mat])
    first, last = np.array(rings[0]), np.array(rings[-1])
    _quad(m, first[[0, 1, 2, 3]], mat, 0.2)
    _quad(m, last[[3, 2, 1, 0]], mat, 0.2)


def _wheel(m, side, zc, R, width, x_face):
    rim_r = R * 0.722
    w = width
    with m.at([side * x_face, R, zc], rot=ry(90.0 * side)):
        # Tyre: axial coordinate from inner side (-w) to the outer sidewall (0).
        prof = [
            (-w + 0.014, rim_r - 0.006), (-w + 0.022, rim_r + 0.026),
            (-w + 0.050, R - 0.042), (-w + 0.090, R - 0.007),
            (-w + 0.120, R), (-0.118, R), (-0.086, R - 0.006),
            (-0.050, R - 0.038), (-0.022, rim_r + 0.028), (-0.012, rim_r + 0.004),
            (-0.002, rim_r - 0.014),
        ]
        with m.at(O, rot=rx(90.0)):
            m.lathe(O, prof, COL["tire"], TEX["tire"], sides=22, soft=0.82, spec=TAG["tire"])
            # Rim outer lip and inner barrel.
            m.lathe(O, [(-0.032, rim_r - 0.006), (-0.010, rim_r + 0.012), (-0.002, rim_r + 0.005),
                        (-0.012, rim_r - 0.020)], COL["rim"], TEX["rim"], sides=22, soft=0.55, spec=TAG["rim"])
            m.lathe(O, [(-0.040, rim_r - 0.020), (-0.030, rim_r - 0.006)], COL["rim"], TEX["rim"],
                    sides=22, soft=0.5, spec=TAG["rim"])
            # Dark backing plate so the body shell never shows through the spokes.
            m.lathe(O, [(-0.038, 0.001), (-0.038, rim_r - 0.008)], COL["cavity"], TEX["cavity"],
                    sides=22, soft=0.25, spec=TAG["cavity"])
            # Brake disc ring and ventilated centre.
            br = 0.206 if R < 0.36 else 0.218
            m.lathe(O, [(-0.030, 0.088), (-0.030, br)], COL["disc"], TEX["disc"], sides=20, soft=0.4, spec=TAG["disc"])
            m.lathe(O, [(-0.030, 0.0005), (-0.030, 0.082)], COL["cavity"], TEX["cavity"], sides=16, soft=0.3, spec=TAG["cavity"])
            # Centre hub and centre-lock nut.
            m.lathe(O, [(-0.036, 0.001), (-0.036, 0.052), (-0.012, 0.052), (-0.006, 0.044)],
                    COL["rim"], TEX["rim"], sides=12, soft=0.5, spec=TAG["rim"])
            m.lathe(O, [(-0.006, 0.0001), (-0.006, 0.030), (0.002, 0.028), (0.004, 0.018)],
                    COL["chrome"], TEX["chrome"], sides=6, soft=0.5, spec=TAG["chrome"])
            m.lathe(O, [(-0.004, 0.012), (-0.004, 0.020)], COL["caliper"], TEX["caliper"], sides=12, soft=0.5, spec=TAG["caliper"])
        # Spokes: ten solid stems forking to twenty short arms at the rim.
        r0, stem_end = 0.050, rim_r * 0.84
        r1 = rim_r - 0.006
        for k in range(10):
            base = k * 36.0 + 18.0
            with m.at(O, rz(base)):
                m.box([0.5 * (r0 + stem_end), 0.0, -0.023], [stem_end - r0, 0.030, 0.026], COL["rim"], TEX["rim"], 1.0, TAG["rim"])
            for off in (-5.6, 5.6):
                with m.at(O, rz(base + off)):
                    m.box([0.5 * (stem_end - 0.006 + r1), 0.0, -0.017], [r1 - stem_end + 0.006, 0.017, 0.019], COL["rim"], TEX["rim"], 1.0, TAG["rim"])
        # Brake caliper at the rear, high on the disc, on both sides.
        ang = 90.0 - 40.0 * side
        _arc_block(m, 0.135, 0.220, ang - 24.0, ang + 24.0, -0.030, -0.004, "caliper", n=6)


def _arch(m, side, zc, R):
    th = np.radians(np.linspace(-14.0, 194.0, 21))
    # Thin dark gap between tyre and painted fender edge.
    r_lo, r_hi = R + 0.003, R + ARCH - 0.024
    g = []
    for t in th:
        row = []
        for r in (r_lo, r_hi):
            z, y = zc + r * cos(t), R + r * sin(t)
            row.append([side * (_side_x(z, y) + 0.003), y, z])
        g.append(row)
    _sheet(m, g, "cavity", soft=0.35, uvscale=0.0)
    # Slim rolled fender lip, conformal and flush with the body side.
    rr = [R + ARCH - 0.020, R + ARCH - 0.006, R + ARCH + 0.022]
    lifts = [0.004, 0.009, 0.004]
    g = []
    for t in th:
        row = []
        for r, lf in zip(rr, lifts):
            z, y = zc + r * cos(t), R + r * sin(t)
            row.append([side * (_side_x(z, y) + lf), y, z])
        g.append(row)
    _sheet(m, g, "paint", soft=0.55, uvscale=0.0)


def _wheel_x(zc, R):
    return _side_x(zc, R) - 0.006


# --------------------------------------------------------------------------------------------
# Rear wing: main plane, endplates, swan-neck uprights
# --------------------------------------------------------------------------------------------
def _extrude_x(m, xc, thick, poly, mat, soft=0.3):
    poly = np.asarray(poly, float)
    n = len(poly)
    ring_l = np.column_stack([np.full(n, xc - thick / 2), poly[:, 1], poly[:, 0]])
    ring_r = np.column_stack([np.full(n, xc + thick / 2), poly[:, 1], poly[:, 0]])
    p = np.vstack([ring_l, ring_r])
    tris = []
    for i in range(1, n - 1):
        tris += [[0, i, i + 1], [n, n + i + 1, n + i]]
    for i in range(n):
        j = (i + 1) % n
        tris += [[i, j, n + j], [i, n + j, n + i]]
    tris = np.array(tris)
    nv, _ = normals(p, tris)
    m.mesh(p, tris, np.zeros((len(p), 2)), COL[mat], TEX[mat], soft=soft, spec=TAG[mat], n=nv)


def _extrude_y(m, yc, thick, poly, mat, soft=0.3):
    poly = np.asarray(poly, float)
    n = len(poly)
    top = np.column_stack([poly[:, 0], np.full(n, yc + thick / 2), poly[:, 1]])
    bot = np.column_stack([poly[:, 0], np.full(n, yc - thick / 2), poly[:, 1]])
    p = np.vstack([top, bot])
    tris = []
    for i in range(1, n - 1):
        tris += [[0, i, i + 1], [n, n + i + 1, n + i]]
    for i in range(n):
        j = (i + 1) % n
        tris += [[i, j, n + j], [i, n + j, n + i]]
    tris = np.array(tris)
    nv, _ = normals(p, tris)
    m.mesh(p, tris, np.zeros((len(p), 2)), COL[mat], TEX[mat], soft=soft, spec=TAG[mat], n=nv)


def _blade(m, xc, pts_zy, width, thick, mat, soft=0.5):
    pts = np.asarray(pts_zy, float)
    n = len(pts)
    rings = []
    for i in range(n):
        p0 = pts[max(i - 1, 0)]
        p1 = pts[min(i + 1, n - 1)]
        t = p1 - p0
        t = t / (np.linalg.norm(t) + 1e-12)
        nv = np.array([-t[1], t[0]])
        z, y = pts[i]
        ring = []
        for sx, sn in [(-1, 1), (1, 1), (1, -1), (-1, -1)]:
            ring.append([xc + sx * width / 2, y + sn * nv[1] * thick / 2, z + sn * nv[0] * thick / 2])
        rings.append(ring)
    rings = np.array(rings)
    m.rings(rings, COL[mat], TEX[mat], soft=soft, spec=TAG[mat])
    _quad(m, rings[0][[3, 2, 1, 0]], mat, 0.2)
    _quad(m, rings[-1], mat, 0.2)


def _wing(m):
    WZ, WY, SPAN = -2.03, 1.305, 0.960
    prof = np.array([
        (0.290, 0.000), (0.230, 0.028), (0.130, 0.044), (0.00, 0.046),
        (-0.14, 0.038), (-0.260, 0.020), (-0.31, 0.005),
        (-0.28, -0.007), (-0.15, -0.015), (-0.01, -0.017), (0.12, -0.016),
        (0.230, -0.010),
    ])
    xs = np.linspace(-SPAN, SPAN, 7)
    grid = np.zeros((len(xs), len(prof), 3))
    for i, x in enumerate(xs):
        curve = 0.014 * (1.0 - (x / SPAN) ** 2)
        grid[i, :, 0] = x
        grid[i, :, 1] = WY + prof[:, 1] + curve
        grid[i, :, 2] = WZ + prof[:, 0]
    p = grid.reshape(-1, 3)
    quads = []
    for i in range(len(xs) - 1):
        for j in range(len(prof)):
            k = (j + 1) % len(prof)
            quads.append([i * len(prof) + j, i * len(prof) + k, (i + 1) * len(prof) + k, (i + 1) * len(prof) + j])
    quads = np.array(quads)
    faces = tri(quads)
    nv, _ = normals(p, faces)
    uv = np.column_stack([p[:, 0] * 0.6, p[:, 2] * 0.8])
    # Split by profile segment: upper skin is body paint, the rest is black.
    upper, dark = [], []
    idx = 0
    for i in range(len(xs) - 1):
        for j in range(len(prof)):
            (upper if j <= 5 else dark).append(quads[idx])
            idx += 1
    m.mesh(p, tri(np.array(upper)), uv, COL["paint"], TEX["paint"], soft=0.7, spec=TAG["paint"], n=nv)
    m.mesh(p, tri(np.array(dark)), uv, COL["trim"], TEX["trim"], soft=0.7, spec=TAG["trim"], n=nv)

    # Tall endplates.
    poly = [(-1.745, 1.460), (-2.10, 1.450), (-2.420, 1.395), (-2.410, 1.165), (-1.965, 1.165), (-1.800, 1.265)]
    for side in (1.0, -1.0):
        _extrude_x(m, side * (SPAN + 0.010), 0.030, poly, "trim", soft=0.45)

    # Swan-neck uprights rising from the rear deck.
    for side in (1.0, -1.0):
        path = [(-1.78, 0.930), (-1.82, 1.060), (-1.88, 1.185), (-1.95, 1.285), (-2.04, 1.338), (-2.12, 1.352)]
        _blade(m, side * 0.42, path, 0.058, 0.034, "trim")


# --------------------------------------------------------------------------------------------
# Surface detail helpers
# --------------------------------------------------------------------------------------------
def _top_patch(m, side, z0, z1, s0, s1, mat, lift=0.005, nz=3, ns=2, soft=0.4):
    zs = np.linspace(z0, z1, nz)
    ss = np.linspace(s0, s1, ns)
    g = []
    for z in zs:
        row = []
        for s in ss:
            p = _top_p(z, side * s) + _top_n(z, side * s) * lift
            row.append(p)
        g.append(row)
    _sheet(m, g, mat, soft=soft, uvscale=0.0)


def _top_plate(m, side, c00, c10, c11, c01, mat, lift=0.005, nz=3, ns=2, soft=0.4):
    """Bilinear patch on the top surface; corners are (z, s) in order rear-inner, front-inner, front-outer, rear-outer."""
    g = []
    for u in np.linspace(0.0, 1.0, nz):
        row = []
        for v in np.linspace(0.0, 1.0, ns):
            z = (1 - u) * (1 - v) * c00[0] + u * (1 - v) * c10[0] + u * v * c11[0] + (1 - u) * v * c01[0]
            s = (1 - u) * (1 - v) * c00[1] + u * (1 - v) * c10[1] + u * v * c11[1] + (1 - u) * v * c01[1]
            row.append(_top_p(z, side * s) + _top_n(z, side * s) * lift)
        g.append(row)
    _sheet(m, g, mat, soft=soft, uvscale=0.0)


def _top_strip(m, side, z0, z1, s_mid, sw, mat, lift=0.004, n=24, soft=0.35):
    g = []
    for z in np.linspace(z0, z1, n):
        row = []
        for s in (s_mid - sw, s_mid + sw):
            row.append(_top_p(z, side * s) + _top_n(z, side * s) * lift)
        g.append(row)
    _sheet(m, g, mat, soft=soft, uvscale=0.0)


def _top_strip_fn(m, side, z0, z1, sfn, sw, mat, lift=0.004, n=24, soft=0.35):
    """Panel seam on the top that drifts across the surface: s = sfn(z)."""
    g = []
    for z in np.linspace(z0, z1, n):
        sm = float(sfn(z))
        row = []
        for s in (sm - sw, sm + sw):
            row.append(_top_p(z, side * s) + _top_n(z, side * s) * lift)
        g.append(row)
    _sheet(m, g, mat, soft=soft, uvscale=0.0)


def _top_cross_strip(m, side, z0, s0, s1, wz, mat, lift=0.004, ns=22, soft=0.35):
    """A seam across the hood at constant z, from s0 to s1."""
    g = []
    for z in (z0 - wz, z0 + wz):
        row = []
        for s in np.linspace(s0, s1, ns):
            row.append(_top_p(z, side * s) + _top_n(z, side * s) * lift)
        g.append(row)
    _sheet(m, g, mat, soft=soft, uvscale=0.0)


def _side_blob(m, side, zc, yc, rz, ry, mat, lift=0.007, power=2.6, nseg=22, rows=2, soft=0.55):
    """A rounded panel that conforms to the body side (superellipse in z,y)."""
    ang = np.linspace(0.0, 2.0 * np.pi, nseg + 1)
    p = [[side * (_side_x(zc, yc) + lift), yc, zc]]
    rings = []
    for t in np.linspace(1.0 / rows, 1.0, rows):
        row = []
        for a in ang:
            c, s = cos(a), sin(a)
            dz = rz * np.sign(c) * abs(c) ** (2.0 / power)
            dy = ry * np.sign(s) * abs(s) ** (2.0 / power)
            z, y = zc + dz * t, yc + dy * t
            row.append([side * (_side_x(z, y) + lift), y, z])
        rings.append(row)
    base = 1
    p += [q for row in rings for q in row]
    tris = []
    m_ = nseg + 1
    for j in range(nseg):
        tris.append([0, base + j, base + j + 1])
    for i in range(rows - 1):
        for j in range(nseg):
            a0 = base + i * m_ + j
            b0 = a0 + m_
            tris += [[a0, b0, b0 + 1], [a0, b0 + 1, a0 + 1]]
    p = np.array(p)
    f = np.array(tris)
    m.mesh(p, f, np.zeros((len(p), 2)), COL[mat], TEX[mat], soft=soft, spec=TAG[mat])


def _side_strip(m, side, pts_zy, width, mat, lift=0.004, soft=0.35):
    """A narrow panel seam line conforming to the body side, resampled along its path."""
    pts = np.asarray(pts_zy, float)
    dense = [pts[0]]
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        n = max(1, int(np.ceil(np.linalg.norm(p1 - p0) / 0.055)))
        for t in np.linspace(0.0, 1.0, n + 1)[1:]:
            dense.append(p0 + (p1 - p0) * t)
    dense = np.asarray(dense)
    g = []
    for i, (z, y) in enumerate(dense):
        p0 = dense[max(i - 1, 0)]
        p1 = dense[min(i + 1, len(dense) - 1)]
        t = p1 - p0
        t = t / (np.linalg.norm(t) + 1e-12)
        nz_, ny_ = -t[1], t[0]
        row = []
        for sgn in (-1.0, 1.0):
            zz = z + sgn * nz_ * width * 0.5
            yy = y + sgn * ny_ * width * 0.5
            row.append([side * (_side_x(zz, yy) + lift), yy, zz])
        g.append(row)
    _sheet(m, g, mat, soft=soft, uvscale=0.0)


# --------------------------------------------------------------------------------------------
# Front end: splitter, intakes, hood vents, headlights, badge
# --------------------------------------------------------------------------------------------
def _headlight(m, side):
    zc, sc = 1.950, 0.800
    p0 = _top_p(zc, side * sc)
    n0 = _top_n(zc, side * sc)
    fwd = np.array([0.0, 0.0, 1.0])
    u = fwd - n0 * (fwd @ n0)
    u /= np.linalg.norm(u)
    v = np.cross(n0, u)
    if v[0] * side < 0.0:
        v = -v
    a, b = 0.210, 0.100
    tilt = radians(-11.0)
    ca, sa = cos(tilt), sin(tilt)

    def surf(ex, ey, lift=0.0):
        """Oval point mapped onto the fender top so the lamp conforms to the barrel."""
        qx = ca * ex - sa * ey
        qy = sa * ex + ca * ey
        z = zc + qx * a * u[2] + qy * b * v[2]
        x = p0[0] + qx * a * u[0] + qy * b * v[0]
        s = side * min(abs(x) / float(_at("w", z)), 0.995)
        return _top_p(z, s) + _top_n(z, s) * lift

    def ring(r, lift, mat, inner=0.0, ox=0.0, oy=0.0, nseg=24, soft=0.8):
        rr = [inner, r] if inner > 0 else [r]
        ang = np.linspace(0, 2 * np.pi, nseg + 1)
        rows = []
        for rad in rr:
            rows.append([surf(ox + rad * cos(t), oy + rad * sin(t), lift) for t in ang])
        p = np.vstack([np.array(rows).reshape(-1, 3)])
        tris = []
        for i in range(len(rr) - 1):
            for j in range(nseg):
                a0 = i * (nseg + 1) + j
                b0 = a0 + nseg + 1
                tris += [[a0, b0, b0 + 1], [a0, b0 + 1, a0 + 1]]
        if inner <= 0:
            cidx = len(p)
            p = np.vstack([p, surf(ox, oy, lift)[None]])
            for j in range(nseg):
                tris.append([cidx, j, j + 1])
        f = np.array(tris)
        m.mesh(p, f, np.zeros((len(p), 2)), COL[mat], TEX[mat], soft=soft, spec=TAG[mat])

    def dome(r0, h0, h1, nseg=24, soft=0.8, mat="lens"):
        """Convex lens: concentric rings shrinking to the centre with a lift profile."""
        ang = np.linspace(0, 2 * np.pi, nseg + 1)
        fr = [1.0, 0.80, 0.60, 0.40, 0.20]
        rows = []
        for f in fr:
            lf = h0 + (h1 - h0) * (1.0 - f * f)
            rows.append([surf(r0 * f * cos(t), r0 * f * sin(t), lf) for t in ang])
        p = np.vstack([np.array(rows).reshape(-1, 3)])
        mm = nseg + 1
        tris = []
        for i in range(len(fr) - 1):
            for j in range(nseg):
                a0 = i * mm + j
                b0 = a0 + mm
                tris += [[a0, b0, b0 + 1], [a0, b0 + 1, a0 + 1]]
        cidx = len(p)
        p = np.vstack([p, surf(0.0, 0.0, h1)[None]])
        last = (len(fr) - 1) * mm
        for j in range(nseg):
            tris.append([cidx, last + j, last + j + 1])
        f = np.array(tris)
        m.mesh(p, f, np.zeros((len(p), 2)), COL[mat], TEX[mat], soft=soft, spec=TAG[mat])

    # Dark gasket, bright bezel, convex dark-blue lens dome with projector and lamp.
    ring(1.00, 0.004, "trim", inner=0.92)
    ring(0.92, 0.011, "chrome", inner=0.82)
    dome(0.82, 0.012, 0.029)
    ring(0.36, 0.0300, "glass", ox=0.20, oy=-0.05)
    ring(0.15, 0.0325, "lamp", ox=0.20, oy=-0.05)


def _front(m):
    zc = HALF + 0.047
    # Splitter blade tucked against the chin and projecting ahead of the bumper.
    _extrude_y(m, 0.104, 0.032, [(-0.86, 2.13), (0.86, 2.13), (0.78, 2.350), (-0.78, 2.350)], "trim", soft=0.4)
    # Central intake and body-colour blade across it.
    _quad(m, [[-0.30, 0.190, zc], [0.30, 0.190, zc], [0.33, 0.480, zc], [-0.33, 0.480, zc]], "cavity", 0.3)
    _quad(m, [[-0.335, 0.322, zc + 0.004], [0.335, 0.322, zc + 0.004], [0.325, 0.358, zc + 0.004], [-0.325, 0.358, zc + 0.004]], "paint", 0.3)
    for side in (1.0, -1.0):
        s = side
        # Big side intake with a vertical fin.
        _quad(m, [[s * 0.350, 0.228, zc], [s * 0.510, 0.234, zc], [s * 0.510, 0.430, zc], [s * 0.355, 0.448, zc]], "cavity", 0.3)
        _quad(m, [[s * 0.425, 0.230, zc + 0.004], [s * 0.453, 0.229, zc + 0.004], [s * 0.462, 0.432, zc + 0.004], [s * 0.431, 0.436, zc + 0.004]], "trim", 0.4)
        # Amber side marker on the bumper corner.
        zm, ym = 2.155, 0.455
        m.box([s * (_side_x(zm, ym) + 0.008), ym, zm], [0.018, 0.036, 0.100], COL["amber"], TEX["amber"], 1.0, TAG["amber"])
        # Black wheel-arch exit blade tucked behind the front wheel.
        m.box([s * (_side_x(0.955, 0.32) + 0.008), 0.320, 0.955], [0.030, 0.340, 0.055], COL["trim"], TEX["trim"], 1.0, TAG["trim"])
        # Slanted hood vents ahead of the cowl.
        _top_plate(m, s, (0.96, 0.260), (1.16, 0.260), (1.38, 0.440), (1.16, 0.440), "cavity", lift=0.006, nz=4, ns=3)
        # Fender-top outlet louvres just behind each front wheel arch.
        for i in range(3):
            z0 = 0.985 + i * 0.056
            _top_plate(m, s, (z0, 0.680), (z0 + 0.032, 0.680), (z0 + 0.024, 0.890),
                       (z0 - 0.006, 0.890), "cavity", lift=0.007, nz=2, ns=5)
        # Hood shut lines: along the fender valley, converging toward the nose, and across it.
        _top_strip_fn(m, s, 0.97, 2.06, lambda z: 0.34 + 0.20 * (1.0 - float(_ss(1.40, 2.00, z))), 0.007, "trim", lift=0.004, n=32)
        _top_cross_strip(m, s, 2.160, 0.06, 0.70, 0.008, "trim", lift=0.004, ns=22)
        # Hood crest.
        _top_patch(m, s, 2.000, 2.046, 0.0, 0.034, "badge", lift=0.006, nz=2, ns=2)
        _headlight(m, s)


# --------------------------------------------------------------------------------------------
# Rear end: light bar, diffuser, exhausts, deck slats
# --------------------------------------------------------------------------------------------
def _rear(m):
    # Full-width tail light housing and glowing strip.
    xs = np.linspace(-0.57, 0.57, 13)

    def ztail(x, off):
        return -HALF - 0.044 + 0.010 * (abs(x) / 0.57) ** 1.8 + off

    g = []
    for y in (0.862, 0.824, 0.786):
        g.append([[x, y, ztail(x, 0.0)] for x in xs])
    _sheet(m, g, "trim", soft=0.35, uvscale=0.0)
    g = []
    for y in (0.842, 0.823, 0.804):
        g.append([[x, y, ztail(x, -0.007)] for x in xs])
    _sheet(m, g, "tail", soft=0.35, uvscale=0.0)
    # Dark lower valance and diffuser fins.
    zv = -HALF - 0.048
    _quad(m, [[-0.56, 0.600, zv + 0.004], [0.56, 0.600, zv + 0.004], [0.47, 0.380, zv], [-0.47, 0.380, zv]], "trim", 0.35)
    for x in (-0.44, -0.22, 0.0, 0.22, 0.44):
        m.box([x, 0.270, -HALF - 0.066], [0.024, 0.130, 0.070], COL["trim"], TEX["trim"], 1.0, TAG["trim"])
    # Twin centre exhausts.
    for x in (-0.110, 0.110):
        with m.at([x, 0.455, -HALF - 0.050], rot=rx(90.0)):
            m.lathe(O, [(-0.060, 0.052), (-0.060, 0.044), (0.000, 0.046), (0.010, 0.040)], COL["chrome"], TEX["chrome"],
                    sides=12, soft=0.6, spec=TAG["chrome"])
            m.lathe(O, [(-0.061, 0.0005), (-0.061, 0.040)], COL["cavity"], TEX["cavity"], sides=12, soft=0.3, spec=TAG["cavity"])
    # Engine deck louvres.
    for side in (1.0, -1.0):
        for z0 in (-1.62, -1.74, -1.86):
            _top_patch(m, side, z0, z0 + 0.065, 0.20, 0.42, "cavity", lift=0.005, nz=2, ns=2)


# --------------------------------------------------------------------------------------------
# Side details: intake, vents, skirt, seams, mirrors, script, antenna
# --------------------------------------------------------------------------------------------
GLYPHS = {
    "G": [((.66, .90), (.12, .90)), ((.12, .90), (.12, .10)), ((.12, .10), (.66, .10)),
          ((.66, .10), (.66, .52)), ((.44, .52), (.66, .52))],
    "T": [((.02, .90), (.78, .90)), ((.40, .90), (.40, .10))],
    "3": [((.10, .90), (.66, .90)), ((.66, .90), (.66, .54)), ((.34, .54), (.62, .54)),
          ((.66, .54), (.66, .10)), ((.10, .10), (.66, .10))],
    "R": [((.10, .10), (.10, .90)), ((.10, .90), (.64, .90)), ((.64, .90), (.64, .54)),
          ((.10, .54), (.64, .54)), ((.40, .54), (.68, .10))],
    "S": [((.66, .90), (.10, .90)), ((.10, .90), (.08, .57)), ((.08, .57), (.34, .52)),
          ((.34, .52), (.62, .47)), ((.62, .47), (.62, .10)), ((.62, .10), (.08, .10))],
}


def _script(m):
    H = 0.190
    Y0 = 0.240
    SLANT = 0.20
    HW = 0.115
    text = [("G", 0.0), ("T", 1.00), ("3", 2.00), ("R", 3.55), ("S", 4.55)]
    LHALF = 2.62 * H
    ZMID = 0.18
    for side in (1.0, -1.0):
        for ch, off in text:
            for (ax, ay), (bx, by) in GLYPHS[ch]:
                a = np.array([off + ax, ay])
                b = np.array([off + bx, by])
                d = b - a
                ln = float(np.linalg.norm(d))
                if ln < 1e-6:
                    continue
                d /= ln
                nv = np.array([-d[1], d[0]]) * HW
                a = a - d * HW * 0.75
                b = b + d * HW * 0.75
                n = max(2, int(np.ceil(ln * H / 0.05)) + 1)
                g = []
                for t in np.linspace(0.0, 1.0, n):
                    p = a + (b - a) * t
                    row = []
                    for sgn in (-1.0, 1.0):
                        q = p + nv * sgn
                        along = q[0] + SLANT * q[1]
                        z = ZMID + side * (LHALF - along * H)
                        yy = Y0 + q[1] * H
                        row.append([side * (_side_x(z, yy) + 0.010), yy, z])
                    g.append(row)
                _sheet(m, g, "script", soft=0.3, uvscale=0.0)


def _side_details(m):
    # Side skirts between the arches.
    zs = np.linspace(-0.66, 0.93, 12)
    for side in (1.0, -1.0):
        g = []
        for z in zs:
            top = [side * (_side_x(z, 0.170) + 0.004), 0.170, z]
            low = [side * (_side_x(z, 0.118) + 0.036), 0.116, z]
            g.append([top, low])
        _sheet(m, g, "trim", soft=0.45, uvscale=0.5)

    # Door shut lines and flush handle.
    for side in (1.0, -1.0):
        _side_strip(m, side, [(1.010, 0.205), (0.985, 0.440), (0.955, 0.660), (0.915, 0.855)], 0.013, "trim", lift=0.0025)
        _side_strip(m, side, [(-0.365, 0.205), (-0.385, 0.460), (-0.415, 0.720), (-0.450, 0.925)], 0.013, "trim", lift=0.0025)
        _side_blob(m, side, -0.235, 0.755, 0.068, 0.015, "trim", lift=0.007, power=3.2, nseg=14, rows=2)

    # Big rear-quarter intake scoop behind each door, with a body-colour lip.
    for side in (1.0, -1.0):
        _side_blob(m, side, -0.600, 0.690, 0.150, 0.160, "cavity", lift=0.009, power=2.6)
        _side_blob(m, side, -0.610, 0.865, 0.130, 0.026, "paint", lift=0.015, power=2.2)

    # Door mirrors: stalk and dark cap, mounted at the base of the A-pillar.
    zm = 0.800
    for side in (1.0, -1.0):
        base = [side * (_side_x(zm + 0.04, 0.850) - 0.015), 0.858, zm + 0.055]
        tip = [side * (_at("w", zm) + 0.075), 0.905, zm - 0.005]
        m.tube([base, tip], 0.016, COL["trim"], TEX["trim"], sides=6, soft=0.5, spec=TAG["trim"])
        prof = []
        for ang in np.linspace(-np.pi / 2, np.pi / 2, 7):
            rr = cos(ang)
            prof.append((0.042 * sin(ang), 0.088 * rr, 0.100 * rr))
        with m.at([side * (_at("w", zm) + 0.108), 0.938, zm - 0.025]):
            m.lathe(O, prof, COL["rim"], TEX["rim"], sides=12, soft=0.75, spec=TAG["rim"], power=0.7)

    # Roof antenna fin.
    _blade(m, 0.0, [(-0.36, 1.308), (-0.40, 1.338), (-0.47, 1.348), (-0.54, 1.332)], 0.024, 0.014, "trim", soft=0.4)

    _script(m)


def make():
    m = Mesh()
    _body(m)
    _cabin(m)
    _front(m)
    _rear(m)
    _side_details(m)
    for side in (1.0, -1.0):
        _arch(m, side, AXLE_F, R_F)
        _arch(m, side, AXLE_R, R_R)
        xf = _wheel_x(AXLE_F, R_F)
        xr = _wheel_x(AXLE_R, R_R)
        _wheel(m, side, AXLE_F, R_F, W_F, xf)
        _wheel(m, side, AXLE_R, R_R, W_R, xr)
    _wing(m)
    return m


if __name__ == "__main__":
    mesh = make()
    packed = mesh.pack()
    print("tris", sum(len(v) // 3 for v in packed.values()))
