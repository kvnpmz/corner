"""Marv's new car for Part 15: an original low poly turquoise fastback coupe.

Metres, Y up, +Z is the front of the car, +X is the car's left when sitting
behind the wheel (screen right seen from the front).  Ground is y = 0, the
car sits at the origin, about 4.5 m long, 1.90 m wide without mirrors and
1.30 m tall.

The body and greenhouse are one continuous ring loft.  All the livery --
glass, lamps, vents, intakes, seams, skirts, tail strip and slats -- is
painted on that 3D body by car/episode_car.glsl in world coordinates, so the
2D design stays locked to the 3D form.
"""

from math import radians as rad

import numpy as np

from model import A, O, Z, align, cos, pi, rx, ry, rz, sin

# material tags shared with episode_car.glsl
PAINT, GLASS, RUBBER, TRIM, CHROME = 20, 21, 22, 23, 24
LAMP, TAIL, CALIPER, RIM, STEEL, FLOOR, WALL = 25, 26, 27, 28, 29, 30, 31
FLARE = 41                              # turquoise fender lips: paint only, no livery

TURQ = "0fb4d6"
GLASS_C = "08121b"
RUBBER_C = "0c0d0f"
TRIM_C = "0e1216"
RIM_C = "1b1e22"
STEEL_C = "555a60"
CHROME_C = "c5cbd1"
CALIPER_C = "ffc21a"
TAIL_C = "f4141a"

# wheels
FRONT_Z, REAR_Z = 1.40, -1.05
FRONT_R, REAR_R = 0.350, 0.365
FRONT_W, REAR_W = 0.300, 0.330
FRONT_X, REAR_X = 0.640, 0.622          # inner face x; outer tyre face 0.940 / 0.952
FRONT_ARCH, REAR_ARCH = 0.425, 0.445
FRONT_FLARE_X, REAR_FLARE_X = 0.885, 0.895
FLARE_DX, FLARE_DR = 0.050, 0.038

# Body/greenhouse cross-section keys, front (+Z) to tail.
# Each half profile has 11 points, bottom centre up the +X side to the roof:
#   0 floor centre 1 floor mid 2 rocker 3 widest low 4 waist 5 shoulder
#   6 fender crest 7 beltline / hood inner 8 roof edge or hood 9 roof or hood 10 top centre
KEYS = [
    (2.225, [(0.00, .200), (.25, .200), (.43, .212), (.50, .255), (.497, .310), (.47, .385),
             (.405, .490), (.33, .470), (.24, .462), (.12, .458), (0.00, .456)]),
    (2.140, [(0.00, .165), (.325, .165), (.56, .178), (.65, .225), (.645, .300), (.61, .415),
             (.53, .585), (.43, .550), (.31, .535), (.15, .528), (0.00, .525)]),
    (2.020, [(0.00, .135), (.39, .135), (.67, .148), (.78, .200), (.775, .360), (.733, .500),
             (.636, .645), (.484, .605), (.296, .585), (.14, .575), (0.00, .572)]),
    (1.860, [(0.00, .120), (.43, .120), (.74, .148), (.86, .200), (.855, .380), (.808, .550),
             (.700, .705), (.533, .660), (.327, .632), (.155, .620), (0.00, .616)]),
    (1.660, [(0.00, .120), (.4475, .120), (.77, .148), (.895, .210), (.89, .400), (.84, .575),
             (.730, .770), (.555, .705), (.34, .672), (.16, .658), (0.00, .652)]),
    (1.400, [(0.00, .120), (.4475, .120), (.77, .148), (.895, .210), (.89, .400), (.84, .600),
             (.730, .822), (.555, .752), (.34, .714), (.16, .700), (0.00, .695)]),
    (1.100, [(0.00, .125), (.4425, .125), (.761, .152), (.885, .215), (.88, .420), (.83, .635),
             (.720, .838), (.55, .800), (.336, .772), (.16, .762), (0.00, .756)]),
    (0.820, [(0.00, .128), (.4375, .128), (.7525, .155), (.875, .218), (.87, .440), (.82, .665),
             (.712, .848), (.545, .822), (.333, .805), (.158, .798), (0.00, .793)]),
    (0.620, [(0.00, .130), (.4325, .130), (.744, .158), (.865, .220), (.86, .450), (.81, .685),
             (.700, .852), (.535, .845), (.328, .838), (.155, .832), (0.00, .828)]),
    (0.360, [(0.00, .120), (.43, .120), (.74, .148), (.86, .215), (.855, .450), (.82, .660),
             (.72, .858), (.615, .868), (.545, 1.020), (.32, 1.085), (0.00, 1.100)]),
    (0.100, [(0.00, .120), (.4325, .120), (.744, .148), (.865, .215), (.86, .465), (.825, .700),
             (.732, .866), (.625, .876), (.545, 1.238), (.335, 1.286), (0.00, 1.298)]),
    (-0.250, [(0.00, .122), (.4375, .122), (.7525, .150), (.875, .220), (.87, .475), (.835, .740),
              (.748, .882), (.64, .892), (.552, 1.250), (.34, 1.292), (0.00, 1.300)]),
    (-0.620, [(0.00, .128), (.4475, .128), (.77, .158), (.895, .228), (.89, .490), (.85, .775),
              (.765, .898), (.66, .908), (.555, 1.215), (.34, 1.245), (0.00, 1.250)]),
    (-0.950, [(0.00, .140), (.4575, .140), (.787, .170), (.915, .235), (.91, .500), (.87, .805),
              (.785, .918), (.68, .928), (.555, 1.125), (.34, 1.150), (0.00, 1.155)]),
    (-1.250, [(0.00, .155), (.4525, .155), (.778, .185), (.905, .245), (.90, .510), (.86, .815),
              (.775, .922), (.675, .928), (.55, .985), (.345, 1.000), (0.00, 1.002)]),
    (-1.500, [(0.00, .175), (.44, .175), (.757, .205), (.88, .265), (.875, .520), (.835, .830),
              (.75, .912), (.65, .908), (.51, .915), (.315, .903), (0.00, .896)]),
    (-1.780, [(0.00, .200), (.4275, .200), (.735, .228), (.855, .285), (.85, .530), (.81, .845),
              (.72, .884), (.62, .878), (.47, .875), (.29, .862), (0.00, .852)]),
    (-2.040, [(0.00, .235), (.40, .235), (.688, .260), (.80, .315), (.795, .545), (.755, .825),
              (.665, .851), (.57, .838), (.42, .830), (.26, .818), (0.00, .808)]),
    (-2.180, [(0.00, .290), (.35, .290), (.602, .310), (.70, .360), (.695, .555), (.65, .785),
              (.565, .802), (.49, .792), (.36, .782), (.22, .772), (0.00, .764)]),
    (-2.250, [(0.00, .330), (.27, .330), (.464, .345), (.54, .390), (.535, .560), (.49, .730),
              (.425, .744), (.37, .735), (.27, .726), (.165, .718), (0.00, .712)]),
]


def _pchip(x, y, xq):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    h = np.diff(x)
    d = np.diff(y, axis=0) / h[:, None, None]
    m = np.zeros_like(y)
    w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    m[1:-1] = np.where(d[:-1] * d[1:] > 0,
                       (3.0 * (h[1:] + h[:-1]))[:, None, None] /
                       (w1[:, None, None] / (d[:-1] + 1e-12) + w2[:, None, None] / (d[1:] + 1e-12)),
                       0.0)
    m[0], m[-1] = d[0], d[-1]
    xq = np.asarray(xq, float)
    i = np.clip(np.searchsorted(x, xq, side="right") - 1, 0, len(x) - 2)
    t = ((xq - x[i]) / h[i])[:, None, None]
    t2, t3 = t * t, t * t * t
    hh = h[i][:, None, None]
    return ((2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * hh * m[i]
            + (-2 * t3 + 3 * t2) * y[i + 1] + (t3 - t2) * hh * m[i + 1])


_KZ = np.array([k[0] for k in KEYS])[::-1]
_KP = np.array([k[1] for k in KEYS])[::-1]      # (keys, 11, 2), z ascending
_STZ = []
for _a, _b in zip(_KZ[:-1], _KZ[1:]):
    _n = max(1, int(np.ceil((_b - _a) / 0.15)))
    _STZ.extend(np.linspace(_a, _b, _n + 1)[:-1])
_STZ.append(_KZ[-1])
_STZ = np.array(_STZ)
_PROF = _pchip(_KZ, _KP, _STZ)                  # (stations, 11, 2)
for _ in range(3):                              # settle the nose and tail pleats
    _PROF[1:-1] = 0.25 * _PROF[:-2] + 0.5 * _PROF[1:-1] + 0.25 * _PROF[2:]


def _ring(prof, z):
    right = prof[1:10]                          # 9 points on the +X side
    pts = np.vstack([prof, right[::-1] * np.array([-1.0, 1.0])])
    return np.column_stack([pts, np.full(len(pts), z)])


def _fan(m, ring, apex, c, spec, tex="flat", soft=0.75):
    n = len(ring)
    p = np.vstack([ring, A(apex, dtype=float)[None]])
    f = np.array([[j, (j + 1) % n, n] for j in range(n)])
    m.mesh(p, f, np.zeros((len(p), 2)), c, tex, soft=soft, spec=spec)


def _well_arc(m, side, outer_x, yc, zc, r_in, r_out, npts=11):
    x = side * (outer_x - 0.012)
    th = np.radians(np.linspace(-16.0, 196.0, npts))
    inner = np.column_stack([np.full(npts, x), yc + r_in * np.sin(th), zc + r_in * np.cos(th)])
    outer = np.column_stack([np.full(npts, x), yc + r_out * np.sin(th), zc + r_out * np.cos(th)])
    p = np.empty((2 * npts, 3))
    p[0::2] = inner
    p[1::2] = outer
    f = np.array([[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(npts - 1)])
    m.mesh(p, f, np.zeros((2 * npts, 2)), TRIM_C, "flat", soft=0.3, spec=TRIM)


def _fender_arch(m, side, zc, yc, R, x_c, dx, dr, npts=10, sides=8):
    th = np.radians(np.linspace(-14.0, 194.0, npts))
    a = np.arange(sides) * 2 * pi / sides
    rings = []
    for t in th:
        r = R + dr * np.sin(a)
        rings.append(np.column_stack([
            side * (x_c + dx * np.cos(a)),
            yc + r * np.sin(t),
            zc + r * np.cos(t),
        ]))
    rings = np.array(rings)
    start = np.tile(rings[0].mean(axis=0), (sides, 1))
    end = np.tile(rings[-1].mean(axis=0), (sides, 1))
    m.rings(np.concatenate([start[None], rings, end[None]]), TURQ, "flat", soft=0.85, spec=FLARE)


def _wheel(m, side, zc, R, width, x_base):
    rim_r = R * 0.70
    with m.at([side * x_base, R, zc], rot=rz(-90.0 * side)):
        prof = [
            (0.018, rim_r),
            (0.003, rim_r + 0.034),
            (0.026, R - 0.006),
            (0.040, R),
            (width - 0.040, R),
            (width - 0.026, R - 0.006),
            (width - 0.003, rim_r + 0.034),
            (width - 0.018, rim_r),
        ]
        m.lathe(O, prof, RUBBER_C, "flat", sides=14, soft=0.85, spec=RUBBER)
        lip = [
            (width - 0.060, rim_r - 0.036),
            (width - 0.024, rim_r - 0.028),
            (width - 0.006, rim_r + 0.000),
            (width - 0.020, rim_r - 0.020),
        ]
        m.lathe(O, lip, RIM_C, "flat", sides=14, soft=0.7, spec=RIM)
        m.lathe(O, [(width - 0.028, 0.0), (width - 0.028, 0.250)], "06080a", "flat",
                sides=12, soft=0.4, spec=TRIM)
        m.lathe(O, [(width - 0.021, 0.0), (width - 0.021, 0.196)], STEEL_C, "flat",
                sides=12, soft=0.4, spec=STEEL)
        with m.at(O, ry(-32.0 * side)):
            m.box([0.0, width - 0.016, 0.152], [0.150, 0.018, 0.072], CALIPER_C, "flat", spec=CALIPER)
        r_hub, r_in = 0.050, rim_r - 0.012
        r_mid, r_len = (r_hub + r_in) / 2, r_in - r_hub
        for k in range(5):
            for off in (-5.5, 5.5):
                with m.at(O, ry(k * 72.0 + off)):
                    m.box([0.0, width - 0.010, r_mid], [0.024, 0.016, r_len], RIM_C, "flat", spec=RIM)
        m.lathe(O, [(width - 0.012, 0.0), (width + 0.002, 0.052)], RIM_C, "flat",
                sides=10, soft=0.6, spec=RIM)
        m.lathe(O, [(width + 0.000, 0.0), (width + 0.004, 0.022)], CHROME_C, "flat",
                sides=10, soft=0.6, spec=CHROME)


def _box(m, center, size, c, spec, rot=None):
    m.box(center, size, c, "flat", scale=1.0, spec=spec, rot=rot)


_GLYPHS = {
    "G": [[(0.072, 0.090), (0.058, 0.103), (0.028, 0.104), (0.008, 0.082), (0.002, 0.048),
           (0.018, 0.015), (0.048, 0.006), (0.076, 0.020), (0.080, 0.050), (0.058, 0.058),
           (0.040, 0.058)]],
    "T": [[(0.010, 0.094), (0.040, 0.101), (0.088, 0.102)],
          [(0.052, 0.100), (0.046, 0.064), (0.034, 0.016), (0.022, 0.004)]],
    "3": [[(0.010, 0.090), (0.036, 0.102), (0.070, 0.100), (0.080, 0.078), (0.058, 0.060),
           (0.030, 0.058), (0.060, 0.050), (0.082, 0.032), (0.066, 0.010), (0.032, 0.004),
           (0.006, 0.020)]],
    "R": [[(0.030, 0.105), (0.024, 0.070), (0.012, 0.028), (0.002, 0.004)],
          [(0.028, 0.096), (0.062, 0.102), (0.082, 0.088), (0.080, 0.068), (0.056, 0.054),
           (0.026, 0.056)],
          [(0.050, 0.055), (0.070, 0.028), (0.090, 0.000)]],
    "S": [[(0.080, 0.092), (0.056, 0.102), (0.020, 0.100), (0.006, 0.080), (0.026, 0.060),
           (0.062, 0.052), (0.082, 0.036), (0.070, 0.014), (0.036, 0.004), (0.010, 0.018)]],
}


def _script(m, side):
    """Black flowing 'GT3 RS' side script, flat ribbon strokes on the lower door."""
    x = side * 0.866
    z_front, z_rear = 0.575, -0.245
    yb = 0.392
    lean = 0.040
    width = 0.028
    centres = [("G", 0.052), ("T", 0.190), ("3", 0.328), ("R", 0.512), ("S", 0.646)]
    hmin, hmax = -0.030, 0.760

    def place(h, y):
        hh = h + lean * (y / 0.105 - 0.5)
        u = min(1.0, max(0.0, (hh - hmin) / (hmax - hmin)))
        z = z_front - u * (z_front - z_rear) if side > 0 else z_rear + u * (z_front - z_rear)
        return np.array([z, yb + y])

    for letter, hc in centres:
        for line in _GLYPHS[letter]:
            pts = [(k, place(hc + h, y)) for k, (h, y) in enumerate(line)]
            n = len(pts)
            p, f = [], []
            for k, (_, q) in enumerate(pts):
                if k == 0:
                    tan = pts[1][1] - q
                elif k == n - 1:
                    tan = q - pts[k - 1][1]
                else:
                    tan = pts[k + 1][1] - pts[k - 1][1]
                tan = tan / max(np.linalg.norm(tan), 1e-9)
                nrm = np.array([-tan[1], tan[0]])
                w = width * (0.5 if k in (0, n - 1) else 1.0)
                for sgn in (-1.0, 1.0):
                    yz = q + sgn * nrm * (w * 0.5)
                    p.append([x, yz[1], yz[0]])
            for k in range(n - 1):
                a, b, c, d = 2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2
                f.append([a, b, c])
                f.append([a, c, d])
            m.mesh(np.array(p), np.array(f), np.zeros((len(p), 2)), TRIM_C, "flat",
                   soft=0.0, spec=TRIM)


def make():
    m = __import__("model").Mesh()

    # --- one continuous body + greenhouse loft ---
    rings = np.stack([_ring(_PROF[i], _STZ[i]) for i in range(len(_STZ))])
    m.rings(rings, TURQ, "flat", soft=0.85, spec=PAINT)
    _fan(m, rings[-1], [0.0, .345, 2.250], TURQ, PAINT)   # front ring is the last station
    _fan(m, rings[0], [0.0, .520, -2.265], TURQ, PAINT)   # tail ring is the first station

    # --- wheels, arch liners and elliptical fender flares ---
    for side in (1.0, -1.0):
        _wheel(m, side, FRONT_Z, FRONT_R, FRONT_W, FRONT_X)
        _wheel(m, side, REAR_Z, REAR_R, REAR_W, REAR_X)
        _well_arc(m, side, FRONT_X + FRONT_W, FRONT_R, FRONT_Z, 0.255, 0.432)
        _well_arc(m, side, REAR_X + REAR_W, REAR_R, REAR_Z, 0.255, 0.462)
        _fender_arch(m, side, FRONT_Z, FRONT_R, FRONT_ARCH, FRONT_FLARE_X, FLARE_DX, FLARE_DR)
        _fender_arch(m, side, REAR_Z, REAR_R, REAR_ARCH, REAR_FLARE_X, FLARE_DX, FLARE_DR)

    # --- side mirrors ---
    for side in (1.0, -1.0):
        m.tube([[side * 0.835, 0.868, 0.450], [side * 0.955, 0.918, 0.420]], 0.022,
               TRIM_C, "flat", sides=6, soft=0.6, spec=TRIM)
        m.ball([side * 0.992, 0.928, 0.410], 0.058, TRIM_C, "flat", sides=8, soft=0.8, spec=TRIM)

    # --- rear wing: airfoil loft, endplates and swan-neck uprights ---
    foil = np.array([
        (1.095, -1.770), (1.136, -1.815), (1.154, -1.915), (1.149, -2.075),
        (1.128, -2.170), (1.092, -2.078), (1.072, -1.915), (1.082, -1.815),
    ])
    xs = [-0.870, -0.44, 0.0, 0.44, 0.870]
    wp = np.stack([np.column_stack([np.full(8, x), foil[:, 0], foil[:, 1]]) for x in xs])
    m.rings(wp, TRIM_C, "flat", soft=0.75, spec=TRIM)
    for side in (1.0, -1.0):
        _box(m, [side * 0.880, 1.108, -1.970], [0.036, 0.270, 0.460], TRIM_C, TRIM)
        m.tube([[side * 0.400, 0.898, -1.785], [side * 0.400, 0.990, -1.805],
                [side * 0.400, 1.062, -1.855], [side * 0.400, 1.080, -1.965]], 0.043,
               TRIM_C, "flat", sides=8, soft=0.7, spec=TRIM)

    # --- splitter lip, diffuser and chrome exhaust tips ---
    _box(m, [0.0, 0.100, 2.175], [1.42, 0.032, 0.15], TRIM_C, TRIM)
    _box(m, [0.0, 0.255, -2.165], [1.08, 0.14, 0.15], TRIM_C, TRIM)
    for x in (-0.36, -0.12, 0.12, 0.36):
        _box(m, [x, 0.218, -2.192], [0.018, 0.11, 0.13], TRIM_C, TRIM)
    for x in (-0.10, 0.10):
        with m.at([x, 0.305, -2.262], rot=rx(-90.0)):
            m.lathe(O, [(0.0, 0.055), (-0.075, 0.055), (-0.075, 0.037),
                        (-0.014, 0.037), (0.0, 0.055)], CHROME_C, "flat",
                    sides=10, soft=0.7, spec=CHROME)
            m.lathe(O, [(-0.032, 0.0), (-0.032, 0.039)], "060708", "flat",
                    sides=8, soft=0.4, spec=TRIM)

    # --- painted black 'GT3 RS' side script ---
    for side in (1.0, -1.0):
        _script(m, side)
    return m
