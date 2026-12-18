"""Parametric 911-style fastback car for the Part 15 scratch shape loop.

Edit PARAMS only. The loft and parts below stay fixed. Every vertex is generated
here by our own code; no reference mesh, vertex array or texture is read.

Units: metres, Y up, +Z is the front of the car, +X is the car's left.
Run the fast clay sheet with:
    LANE=car sh experiments/part15/run experiments/part15/car/preview.py
"""

from math import pi

import numpy as np

from model import A, O, Mesh, rx, ry, rz

# --------------------------------------------------------------------------------------------
# The knobs. Change one or two values per pass, run preview.py, look at preview.png.
# --------------------------------------------------------------------------------------------
PARAMS = dict(
    # Overall size (metres)
    length=4.57,
    width=1.90,
    height=1.28,
    front_overhang=0.95,
    rear_overhang=1.16,
    wheel_front_r=0.350,
    wheel_rear_r=0.365,
    wheel_front_w=0.295,
    wheel_rear_w=0.330,
    wheel_inset=-0.020,

    # Side view centreline from nose (+z) to tail (-z), (z, y).
    top=[
        (2.285, 0.53), (2.18, 0.61), (1.90, 0.69), (1.335, 0.78), (0.72, 0.88),
        (0.52, 0.92), (0.05, 1.20), (-0.12, 1.28), (-0.40, 1.275),
        (-0.80, 1.17), (-1.22, 1.02), (-1.58, 0.96), (-1.95, 0.935), (-2.285, 0.92),
    ],

    # Body shoulder or beltline y at z: the bottom of the greenhouse.
    belt=[
        (2.285, 0.44), (1.335, 0.70), (0.72, 0.79), (-0.30, 0.84),
        (-1.08, 0.82), (-1.70, 0.81), (-2.285, 0.70),
    ],

    # Body half-width at z. width at the rear axle should be close to width / 2.
    width_keys=[
        (2.285, 0.64), (2.18, 0.80), (1.90, 0.88), (1.335, 0.925), (0.52, 0.875),
        (-0.30, 0.86), (-1.125, 0.95), (-1.70, 0.935), (-2.10, 0.86), (-2.285, 0.64),
    ],

    # Floor line y at z.
    floor=[
        (2.285, 0.15), (2.18, 0.14), (1.335, 0.14), (0.0, 0.13), (-1.125, 0.16),
        (-2.10, 0.22), (-2.285, 0.31),
    ],

    # Cross-section shape
    rocker_taper=0.84,          # half-width at the very bottom edge as a share of width
    rocker_rise=0.35,           # how fast the side reaches full width from floor to beltline
    lower_power=0.80,
    upper_width_power=0.42,     # smaller makes the roof shoulder wider
    upper_height_power=1.25,    # smaller fills the roof crown higher
    stations=36,

    # Wheel arch lips
    arch_clearance=0.035,       # arch radius above wheel radius
    arch_thick=0.036,
    arch_dx=0.045,

    # Rear wing
    wing_span=1.80,
    wing_z=-1.97,
    wing_y=1.24,
    wing_chord=0.46,
    wing_thick=0.050,
    wing_endplate_h=0.26,
    wing_upright_x=0.42,

    # Bumpers
    splitter_width=1.56,
    diffuser_width=1.08,
)

TURQ = "0fb4d6"
TRIM = "0e1216"
RUBBER = "0c0d0f"
RIM = "1b1e22"
STEEL = "555a60"
CHROME = "c5cbd1"
CALIPER = "ffc21a"


def _pchip(x, y, xq):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    h = np.diff(x)
    d = np.diff(y, axis=0) / h[:, None, None] if y.ndim > 1 else np.diff(y) / h
    m = np.zeros_like(y)
    w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    if y.ndim > 1:
        m[1:-1] = np.where(d[:-1] * d[1:] > 0,
                           (3.0 * (h[1:] + h[:-1]))[:, None, None] /
                           (w1[:, None, None] / (d[:-1] + 1e-12) + w2[:, None, None] / (d[1:] + 1e-12)),
                           0.0)
    else:
        m[1:-1] = np.where(d[:-1] * d[1:] > 0,
                           (3.0 * (h[1:] + h[:-1])) /
                           (w1 / (d[:-1] + 1e-12) + w2 / (d[1:] + 1e-12)), 0.0)
    m[0], m[-1] = d[0], d[-1]
    xq = np.asarray(xq, float)
    i = np.clip(np.searchsorted(x, xq, side="right") - 1, 0, len(x) - 2)
    t = (xq - x[i]) / h[i]
    hh = h[i]
    if y.ndim > 1:
        t, t2, t3, hh = t[:, None, None], (t * t)[:, None, None], (t ** 3)[:, None, None], hh[:, None, None]
    else:
        t2, t3 = t * t, t ** 3
    return ((2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * hh * m[i]
            + (-2 * t3 + 3 * t2) * y[i + 1] + (t3 - t2) * hh * m[i + 1])


def _table(keys):
    keys = sorted(keys)
    z = np.array([a for a, _ in keys], float)
    v = np.array([b for _, b in keys], float)
    return z, v


def _at(keys, q):
    z, v = _table(keys)
    return float(_pchip(z, v, np.atleast_1d(np.asarray(q, float)))[0])


def _fan(m, ring, apex, c):
    n = len(ring)
    p = np.vstack([ring, A(apex, dtype=float)[None]])
    f = np.array([[j, (j + 1) % n, n] for j in range(n)])
    m.mesh(p, f, np.zeros((len(p), 2)), c, "flat", soft=0.75, spec=0)


def _half_profile(p, z):
    top = _at(p["top"], z)
    belt = min(_at(p["belt"], z), top - 0.03)
    floor = _at(p["floor"], z)
    belt = max(belt, floor + 0.05)
    w = max(_at(p["width_keys"], z), 0.20)
    pts = [(0.0, floor)]
    for v in (0.0, 0.34, 0.67, 1.0):
        s = np.sin(np.pi / 2 * min(v / p["rocker_rise"], 1.0)) ** p["lower_power"]
        x = w * (p["rocker_taper"] + (1.0 - p["rocker_taper"]) * s)
        y = floor + (belt - floor) * v
        pts.append((x, y))
    for u in (0.20, 0.45, 0.70, 0.90):
        x = w * np.cos(np.pi / 2 * u) ** p["upper_width_power"]
        y = belt + (top - belt) * np.sin(np.pi / 2 * u) ** p["upper_height_power"]
        pts.append((x, y))
    pts.append((0.0, top))
    return A(pts)


def _ring(prof, z):
    right = prof[1:9]
    pts = np.vstack([prof, right[::-1] * np.array([-1.0, 1.0])])
    return np.column_stack([pts, np.full(len(pts), z)])


def _wheel(m, side, zc, R, width, x_base):
    rim_r = R * 0.70
    with m.at([side * x_base, R, zc], rot=rz(-90.0 * side)):
        prof = [
            (0.018, rim_r), (0.003, rim_r + 0.034), (0.026, R - 0.006), (0.040, R),
            (width - 0.040, R), (width - 0.026, R - 0.006), (width - 0.003, rim_r + 0.034),
            (width - 0.018, rim_r),
        ]
        m.lathe(O, prof, RUBBER, "flat", sides=14, soft=0.85, spec=0)
        lip = [(width - 0.060, rim_r - 0.036), (width - 0.024, rim_r - 0.028),
               (width - 0.006, rim_r), (width - 0.020, rim_r - 0.020)]
        m.lathe(O, lip, RIM, "flat", sides=14, soft=0.7, spec=0)
        m.lathe(O, [(width - 0.028, 0.0), (width - 0.028, 0.250)], "06080a", "flat",
                sides=12, soft=0.4, spec=0)
        m.lathe(O, [(width - 0.021, 0.0), (width - 0.021, 0.196)], STEEL, "flat",
                sides=12, soft=0.4, spec=0)
        with m.at(O, ry(-32.0 * side)):
            m.box([0.0, width - 0.016, 0.152], [0.150, 0.018, 0.072], CALIPER, "flat", spec=0)
        r_hub, r_in = 0.050, rim_r - 0.012
        r_mid, r_len = (r_hub + r_in) / 2, r_in - r_hub
        for k in range(5):
            for off in (-5.5, 5.5):
                with m.at(O, ry(k * 72.0 + off)):
                    m.box([0.0, width - 0.010, r_mid], [0.024, 0.016, r_len], RIM, "flat", spec=0)
        m.lathe(O, [(width - 0.012, 0.0), (width + 0.002, 0.052)], RIM, "flat", sides=10, soft=0.6, spec=0)
        m.lathe(O, [(width, 0.0), (width + 0.004, 0.022)], CHROME, "flat", sides=10, soft=0.6, spec=0)


def _arch(m, side, zc, yc, arch_r, x_c, dx, dr, npts=11, sides=8):
    th = np.radians(np.linspace(-14.0, 194.0, npts))
    a = np.arange(sides) * 2 * pi / sides
    rings = []
    for t in th:
        r = arch_r + dr * np.sin(a)
        rings.append(np.column_stack([
            side * (x_c + dx * np.cos(a)), yc + r * np.sin(t), zc + r * np.cos(t),
        ]))
    rings = np.array(rings)
    start = np.tile(rings[0].mean(axis=0), (sides, 1))
    end = np.tile(rings[-1].mean(axis=0), (sides, 1))
    m.rings(np.concatenate([start[None], rings, end[None]]), TURQ, "flat", soft=0.85, spec=0)


def _box(m, center, size, c=TRIM, rot=None):
    m.box(center, size, c, "flat", scale=1.0, spec=0, rot=rot)


def make():
    p = PARAMS
    m = Mesh()
    L, W = p["length"], p["width"]
    z_nose, z_tail = L / 2, -L / 2
    z_front = L / 2 - p["front_overhang"]
    z_rear = -L / 2 + p["rear_overhang"]
    rf, rr = p["wheel_front_r"], p["wheel_rear_r"]

    # --- one continuous body and greenhouse loft ---
    zs = np.linspace(z_tail, z_nose, int(p["stations"]))
    rings = np.stack([_ring(_half_profile(p, z), z) for z in zs])
    m.rings(rings, TURQ, "flat", soft=0.82, spec=0)
    _fan(m, rings[-1], [0.0, 0.5 * (_at(p["floor"], z_nose) + _at(p["top"], z_nose)), z_nose], TURQ)
    _fan(m, rings[0], [0.0, 0.5 * (_at(p["floor"], z_tail) + _at(p["top"], z_tail)), z_tail], TURQ)

    # --- wheels and fender arch lips ---
    outer = W / 2 - p["wheel_inset"]
    for side in (1.0, -1.0):
        _wheel(m, side, z_front, rf, p["wheel_front_w"], outer - p["wheel_front_w"])
        _wheel(m, side, z_rear, rr, p["wheel_rear_w"], outer - p["wheel_rear_w"])
        for zc, R, wd in ((z_front, rf, p["wheel_front_w"]), (z_rear, rr, p["wheel_rear_w"])):
            body_w = _at(p["width_keys"], zc)
            _arch(m, side, zc, R, R + p["arch_clearance"], body_w - 0.025, p["arch_dx"], p["arch_thick"])

    # --- side mirrors ---
    zm = 0.47
    base_x = _at(p["width_keys"], zm) - 0.03
    for side in (1.0, -1.0):
        m.tube([[side * base_x, _at(p["belt"], zm) + 0.03, zm + 0.03],
                [side * (W / 2 + 0.03), _at(p["belt"], zm) + 0.08, zm - 0.02]], 0.022,
               TRIM, "flat", sides=6, soft=0.6, spec=0)
        m.ball([side * (W / 2 + 0.06), _at(p["belt"], zm) + 0.09, zm - 0.03], 0.058,
               TRIM, "flat", sides=8, soft=0.8, spec=0)

    # --- rear wing: airfoil loft, endplates and swan neck uprights ---
    cy, cz, c, t, span = p["wing_y"], p["wing_z"], p["wing_chord"], p["wing_thick"], p["wing_span"]
    foil = [(0.50, 0.0), (0.30, 0.55), (-0.05, 0.62), (-0.50, 0.10),
            (-0.25, -0.30), (0.10, -0.50), (0.38, -0.28)]
    xs = [-span / 2, -span / 4, 0.0, span / 4, span / 2]
    wp = np.stack([np.column_stack([np.full(len(foil), x),
                                    cy + np.array([q[1] for q in foil]) * t,
                                    cz + np.array([q[0] for q in foil]) * c]) for x in xs])
    m.rings(wp, TRIM, "flat", soft=0.75, spec=0)
    deck_y = _at(p["top"], cz + 0.20)
    for side in (1.0, -1.0):
        _box(m, [side * (span / 2 + 0.01), cy - 0.05, cz], [0.036, p["wing_endplate_h"], c * 1.22])
        ux = side * p["wing_upright_x"]
        m.tube([[ux, deck_y - 0.03, cz + 0.22], [ux, deck_y + 0.06, cz + 0.20],
                [ux, cy - 0.06, cz + 0.13], [ux, cy - 0.01, cz + 0.07]], 0.042,
               TRIM, "flat", sides=8, soft=0.7, spec=0)

    # --- splitter, diffuser and exhaust tips ---
    _box(m, [0.0, 0.095, z_nose - 0.11], [p["splitter_width"], 0.032, 0.22])
    _box(m, [0.0, 0.245, z_tail + 0.12], [p["diffuser_width"], 0.13, 0.20])
    for x in (-0.30, -0.10, 0.10, 0.30):
        _box(m, [x, 0.210, z_tail + 0.09], [0.018, 0.11, 0.17])
    for x in (-0.10, 0.10):
        with m.at([x, 0.305, z_tail + 0.01], rot=rx(-90.0)):
            m.lathe(O, [(0.0, 0.055), (-0.075, 0.055), (-0.075, 0.037),
                        (-0.014, 0.037), (0.0, 0.055)], CHROME, "flat", sides=10, soft=0.7, spec=0)
            m.lathe(O, [(-0.032, 0.0), (-0.032, 0.039)], "060708", "flat", sides=8, soft=0.4, spec=0)
    return m
