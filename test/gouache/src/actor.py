"""Bram: the man at the kitchen table.

Built for one seated, medium-close shot: chunky sweater hull, thick arms,
one hand wrapped around a stoneware mug, the other resting on the table.
His head is the reshaped MakeHuman base used by earlier tests; the face
painting lives in the texture map authored in art_actor.py.
"""

from math import pi

import numpy as np

from model import A, O, X, Y, Z, col, cos, data, ease, mix, norm, rx, ry, rz, sin, sat

head = dict(np.load(data / "renzo.npz"))

MUG = A([-0.118, 0.0, -0.078])   # mug centre on the table
MUG_R = 0.044
MUG_H = 0.106


def gauss(x):
    return np.exp(-x * x)


def surface(m, p, uv, c, tex, tag=0, smooth=0.48):
    p = A(p)
    rows, cols = p.shape[:2]
    i = np.arange(rows * cols).reshape(rows, cols)[:-1, :-1].flatten()
    faces = np.stack([i, i + 1, i + 1 + cols, i + cols], 1)
    m.mesh(p.reshape(-1, 3), faces, A(uv).reshape(-1, 2), c, tex, smooth, tag)


def face(m, t, blink, smile, brow, gaze, look):
    """Head mesh, heavily reshaped toward a broad, heavy-jawed face."""
    d = head
    base = d["base"]
    x, y, z = base.T
    asym = 0.8 + 0.25 * ease((-x + 0.015) / 0.035)
    p = (
        base
        + d["close"] * blink
        + smile * asym[:, None] * d["smile"]
        + brow * d["brow"]
        + 0.25 * brow * d["inner"]
        + (-0.215 + 0.52 * smile) * (1 - blink) * d["squint"]
    )
    # broad cheekbones
    p[:, 0] *= 1 + 0.105 * gauss((y + 0.074) / 0.028) * ease((z + 0.011) / 0.069)
    # bigger, rounder nose: forward at the tip, wider bridge
    p[:, 2] -= 0.010 * ease((z - 0.090) / 0.022) * gauss((y + 0.043) / 0.022)
    p[:, 0] *= 1 + 0.10 * gauss((y + 0.043) / 0.018) * ease((z - 0.055) / 0.03)
    # heavier brow ridge
    p[:, 2] -= 0.005 * ease((z - 0.088) / 0.02) * gauss((y - 0.016) / 0.013) * ease((0.052 - abs(x)) / 0.02)
    # square jaw and chin
    p[:, 0] *= 1 + 0.075 * gauss((y + 0.088) / 0.032) * ease((z + 0.025) / 0.08)
    p[:, 2] -= 0.006 * ease((-y - 0.088) / 0.026) * ease((0.03 - z) / 0.05)
    p[:, 1] -= 0.004 * ease((-y - 0.104) / 0.012) * ease((0.03 - z) / 0.05)
    # neck: keep a thick column and shorten the MakeHuman neck a little
    neck = ease((-y - 0.112) / 0.052)
    p[:, 0] *= 1 - 0.77 * neck
    p[:, 2] *= 1 - 0.55 * ease((-y - 0.132) / 0.038) * ease((0.02 - z) / 0.08)
    p[:, 1] += 0.058 * ease((-y - 0.132) / 0.038)
    # push the ears out slightly
    p[:, 0] *= 1 + 0.015 * ease((abs(x) - 0.066) / 0.015)
    m.mesh(p, d["faces"], d["uv"] * [1, -1] + [0, 1], base * 1000, "head", 0.85, 1)
    for s in [-1, 1]:
        center = d["eye"] * [1.045 * s, 1, 1] + [0, -0.0012, 0.0001 - 0.0016 * blink]
        with m.at(center):
            m.ball(O, [0.0170, 0.0150, 0.0158], "c9b49c", "flat", 18, tag=5)
            with m.at(O, ry(gaze + 6 * s) @ rx(-look)):
                m.ball([0, 0, 0.0138], [0.0102, 0.0096, 0.0028], "8a5a34", "iris", 14, tag=5)
                m.ball([0, 0, 0.0157], [0.0054, 0.0050, 0.0015], "160e0b", "flat", 10, tag=5)
                m.ball([-0.0030, 0.0032, 0.0168], [0.0013, 0.0013, 0.0007], "ffe8b8", "flat", 6, tag=5)


def hair(m, t):
    """Chunky, side-swept low-poly hair cap with a few carved locks."""
    n = 26
    a = np.linspace(0, 2 * pi, n + 1)[:-1]
    cy, cz = 0.018, -0.008
    rx_, rz_ = 0.093, 0.100
    rows = []
    tones = []
    vs = []
    rng = np.random.default_rng(77)
    # hairline height around the head: front, temples, over ears, nape
    frontness = np.maximum(np.cos(a), 0)
    backness = np.maximum(-np.cos(a), 0)
    y_edge = 0.050 * frontness ** 1.3 + 0.004 - 0.068 * backness ** 0.85
    y_edge += 0.005 * np.sin(a * 3.0 + 0.6) * frontness
    # side part on his right (screen-left): hairline steps up there, then sweeps right
    part = gauss((np.sin(a) + 0.35) / 0.25) * frontness * 0.018
    y_edge += part
    e_edge = np.arcsin(np.clip((y_edge - cy) / 0.112, -0.95, 0.95))
    for k, u in enumerate([0.0, 0.16, 0.36, 0.58, 0.80, 1.0]):
        e = e_edge + (pi / 2 - e_edge) * (u ** 0.85)
        ce, se = np.cos(e), np.sin(e)
        # superellipse-ish skull with a little extra volume at the back/top
        sweep = 0.016 * (u ** 1.6) * np.sin(a * 0.5 + 0.4)
        backvol = 1 + 0.12 * backness * (0.4 + 0.6 * u)
        swell = 1 + 0.10 * np.sin(pi * u) + 0.02 * np.sin(3 * a + 5 * u)
        px = np.sin(a) * ce * rx_ * swell * backvol + sweep
        pz = np.cos(a) * ce * rz_ * swell + cz - 0.012 * (1 - u) * frontness
        py = cy + se * 0.113
        # lift the front quiff and knock the silhouette out of roundness
        py += 0.020 * (u ** 2) * (frontness ** 1.5) + 0.018 * u * (1 - u) * np.sin(a * 2 + 0.6)
        pz += 0.012 * u * frontness ** 2
        if 0 < k < 5:
            j = rng.normal(0, 0.0045, (n, 3))
            px = px + j[:, 0]
            py = py + j[:, 1] * 0.8
            pz = pz + j[:, 2]
        ring = np.stack([px, py, pz], 1)
        if k == 0:
            ring = ring * A([0.96, 1, 0.96])
        rows.append(np.vstack([ring, ring[:1]]))
        light = (0.52 + 0.62 * u ** 0.7 - 0.22 * np.maximum(-np.sin(a), 0) + 0.14 * np.maximum(np.sin(a), 0)) * 0.82
        warm = 0.5 + 0.5 * np.sin(a)
        tone = light[:, None] * mix(A([0.80, 0.79, 0.90])[None, :], A([1.12, 1.05, 0.94])[None, :], warm[:, None])
        tones.append(np.vstack([tone, tone[:1]]))
        vs.append(u)
    p = A(rows)
    n2 = n + 1
    idx = np.arange(len(rows) * n2).reshape(len(rows), n2)
    i = idx[:-1, :-1].ravel()
    k = idx[:-1, 1:].ravel()
    faces = np.stack([i, k, k + n2, i + n2], 1)
    uvgrid = np.stack(np.meshgrid(np.arange(n2) / n, vs), 2)
    uv = uvgrid.reshape(-1, 2) * [0.92, 0.78] + [0.03, 0.16]
    cc = A(tones).reshape(-1, 3)
    m.mesh(p.reshape(-1, 3), faces, uv, cc, "hair", 0.22, 3)

    # A few chunky swept locks on the front crown.
    locks = [
        ([(-0.060, 0.070, 0.078), (-0.030, 0.104, 0.094), (0.022, 0.113, 0.098), (0.066, 0.090, 0.086), (0.082, 0.055, 0.068)],
         [0.010, 0.022, 0.025, 0.019, 0.004]),
        ([(-0.020, 0.086, 0.086), (0.010, 0.103, 0.100), (0.050, 0.100, 0.092), (0.080, 0.072, 0.074)],
         [0.010, 0.017, 0.016, 0.003]),
        ([(-0.082, 0.038, 0.054), (-0.072, 0.076, 0.074), (-0.040, 0.098, 0.090), (-0.004, 0.104, 0.094)],
         [0.006, 0.016, 0.018, 0.006]),
        ([(0.026, 0.064, 0.086), (0.044, 0.060, 0.084), (0.060, 0.050, 0.078)],
         [0.005, 0.007, 0.002]),
    ]
    for j, (pts, rs) in enumerate(locks):
        pts = A(pts) + [0, 0, 0]
        c = np.linspace(1.24, 0.76, len(pts))[:, None] * A([1.06, 0.98, 0.92])
        m.tube(pts, A(rs), c, "hair", 5, 0.16, 3, tile=(0.30, 0.42), ref=Y)


def torso(m, breath):
    """Bulky knit torso. UV y maps waist (bottom) to shoulder (top)."""
    x0, z0 = -0.055, -0.325
    a = np.linspace(-pi, pi, 25)
    rows = [
        (-0.02, 0.168, 0.116, 0.000, 0.56),
        (0.045, 0.180, 0.128, 0.000, 0.66),
        (0.105, 0.193, 0.140, 0.004, 0.80),
        (0.170, 0.203, 0.147, 0.008, 0.90),
        (0.232, 0.211, 0.150, 0.008, 0.97),
        (0.292, 0.218, 0.146, 0.002, 1.00),
        (0.340, 0.214, 0.131, -0.006, 0.95),
        (0.376, 0.180, 0.113, -0.010, 0.86),
        (0.402, 0.120, 0.094, -0.008, 0.74),
        (0.414, 0.084, 0.078, -0.006, 0.62),
    ]
    top_y, bot_y = rows[-1][0], rows[0][0]
    pts, uv, cc = [], [], []
    s = np.sin(a)
    c = np.cos(a)
    for y, w, d, zo, tone in rows:
        yb = y + breath * (0.3 + 0.7 * ease((y + 0.02) / 0.35))
        # superellipse cross-section, squared off + soft vertical folds
        px = w * np.sign(s) * np.abs(s) ** 0.86
        pz = z0 + zo + d * np.sign(c) * np.abs(c) ** 0.80
        pz += 0.006 * np.cos(5 * a + y * 20) * ease(0.16 - abs(y - 0.13) * 2.0)
        px += 0.004 * np.sin(4 * a + 9 * y)
        pts.append(np.stack([x0 + px, yb + 0 * a, pz], 1))
        uv.append(np.stack([(a / (2 * pi)) + 0.5, np.full_like(a, 1.0 - (top_y - y) / (top_y - bot_y) * 0.94)], 1))
        # baked paint light: lamp is front-right (screen right = +X)
        rlit = 0.5 + 0.5 * s                       # 1 on his left (screen right)
        front = np.maximum(c, 0)
        shade = 0.72 + 0.20 * rlit + 0.10 * front
        shade *= 1 - 0.30 * ease((0.10 - y) / 0.10)           # table shadow at the bottom
        shade *= 1 - 0.20 * ease((y - 0.33) / 0.08) * (1 - front)   # shoulder top falls back
        shade *= 0.965 + 0.065 * np.cos(4 * a + 2.2 + y * 30.0)    # soft knit folds
        tint = tone * shade
        warm = np.clip(0.25 + 0.6 * rlit, 0, 1)
        cols = mix(A([0.82, 0.80, 0.90])[None, :], A([1.14, 1.04, 0.90])[None, :], warm[:, None])
        cc.append(cols * tint[:, None])
    surface(m, A(pts), A(uv), A(cc).reshape(-1, 3), "knit", 0, 0.34)


def neck(m, H, tint=1.0):
    theta = np.arange(14) * pi * 2 / 13.0
    rows, cols = [], []
    for h, r, dz, shade in [
        (0.365, 0.068, -0.305, 0.52),
        (0.400, 0.064, -0.300, 0.68),
        (0.440, 0.061, -0.292, 0.82),
        (H[1] - 0.075, 0.060, H[2] - 0.026, 0.86),
        (H[1] - 0.050, 0.062, H[2] - 0.012, 0.82),
    ]:
        rows.append(np.stack([-0.055 + r * np.sin(theta), h + 0 * theta, dz + r * np.cos(theta)], 1))
        warm = 0.5 + 0.5 * np.sin(theta)
        cols.append(shade * tint * mix(A([0.74, 0.68, 0.74])[None, :], A([1.12, 1.02, 0.90])[None, :], warm[:, None]))
    m.rings(A(rows), A(cols).reshape(-1, 3), "skin", 0.5, 0, tile=(0.62, 0.44))


def collar(m):
    """Rolled teal shawl collar around the neck and down the chest."""
    x0 = -0.055
    pts = [
        [x0 + 0.012, 0.190, -0.146], [x0 - 0.052, 0.225, -0.153], [x0 - 0.092, 0.290, -0.174],
        [x0 - 0.106, 0.358, -0.220], [x0 - 0.090, 0.402, -0.288], [x0 - 0.020, 0.422, -0.356],
        [x0 + 0.058, 0.412, -0.350], [x0 + 0.104, 0.374, -0.262], [x0 + 0.094, 0.306, -0.178],
        [x0 + 0.054, 0.232, -0.146], [x0 + 0.004, 0.202, -0.154],
    ]
    rs = [0.013, 0.022, 0.029, 0.032, 0.033, 0.034, 0.033, 0.031, 0.028, 0.021, 0.013]
    pts = A(pts)
    env = A([0.70, 0.80, 0.90, 0.96, 0.86, 0.78, 0.92, 1.14, 1.10, 0.94, 0.82])
    warm = A([0.30, 0.36, 0.44, 0.50, 0.46, 0.42, 0.58, 0.88, 0.82, 0.62, 0.48])
    c = env[:, None] * mix(A([0.80, 0.80, 0.94])[None, :], A([1.06, 1.10, 1.02])[None, :], warm[:, None])
    m.tube(pts, A(rs), c, "knit_teal", 9, 0.34, 0, tile=(0.5, 1.5), ref=Z)
    # cream ribbed neckline peeking above the collar
    m.lathe(
        [x0, 0.392, -0.300],
        [(0.0, 0.072, 0.074), (0.020, 0.070, 0.072), (0.030, 0.063, 0.064), (0.024, 0.056, 0.056)],
        [0.74, 0.86, 0.92, 0.60],
        "knit",
        14,
        0.45,
        0,
        tile=(0.55, 0.30),
        ofs=(0.0, 0.62),
    )


def sleeve(m, sh, el, n=10, t0=0.0):
    """Knit upper sleeve from shoulder to rolled cuff at the elbow."""
    upper = norm(el - sh)
    a = np.arange(n) * 2 * pi / n
    rings_, tones, vs = [], [], []
    prof = [(-0.12, 0.060, 0.052, 0.90), (0.04, 0.079, 0.075, 1.0), (0.28, 0.081, 0.077, 1.04),
            (0.55, 0.076, 0.072, 1.0), (0.80, 0.071, 0.068, 0.95), (0.95, 0.068, 0.065, 0.90)]
    for u, r, dep, val in prof:
        p = mix(sh, el, u)
        x = norm(np.cross(upper, Z))
        z = np.cross(x, upper)
        f = 1 + 0.035 * np.sin(4 * a + 12 * u) + 0.02 * np.cos(3 * a - 16 * u)
        ring = p + np.outer(r * np.sin(a) * f, x) + np.outer(dep * np.cos(a) * f, z)
        rings_.append(ring)
        # baked light: lamp front-right, folds darken at the underside
        lit = 0.74 + 0.20 * np.cos(a - 0.5) - 0.26 * ease((0.34 - ring[:, 1]) / 0.25)
        tones.append(val * lit[..., None] * mix(A([0.80, 0.78, 0.86])[None, :], A([1.10, 1.02, 0.92])[None, :],
                                                (0.35 + 0.65 * (0.5 + 0.5 * np.cos(a - 0.5)))[:, None]))
        vs.append(0.94 - 0.62 * max(0.0, u))  # image-space v: shoulder -> elbow uses top bands
    m.rings(A(rings_), A(tones).reshape(-1, 3), "knit", 0.36, 0, v=A(vs))
    # rolled cuff: thick ring at the elbow
    d = upper
    ref = norm(np.cross(d, Z))
    ez = np.cross(ref, d)
    c0 = el - d * 0.012
    cu, cv_ = [], []
    for u, r, val in [(-0.030, 0.060, 0.80), (-0.018, 0.072, 1.02), (0.012, 0.074, 1.04), (0.036, 0.071, 0.96),
                      (0.044, 0.059, 0.72)]:
        ring = c0 + d * u + np.outer(r * np.sin(a), ref) + np.outer(r * 0.94 * np.cos(a), ez)
        cu.append(ring)
        cv_.append(val * (0.74 + 0.22 * np.cos(a - 0.5))[:, None] * mix(A([0.80, 0.80, 0.90])[None, :],
                                                               A([1.10, 1.02, 0.92])[None, :],
                                                               (0.35 + 0.65 * (0.5 + 0.5 * np.cos(a - 0.5)))[:, None]))
    m.rings(A(cu), A(cv_).reshape(-1, 3), "knit_teal", 0.4, 0, tile=(0.55, 0.7))


def forearm(m, el, wr, r0=0.050, r1=0.037):
    d = norm(wr - el)
    a = np.arange(10) * 2 * pi / 10
    x = norm(np.cross(d, Z))
    z = np.cross(x, d)
    rings_, tones = [], []
    for u, rr, val in [(-0.04, r0 * 1.02, 0.86), (0.15, r0, 1.0), (0.45, (r0 + r1) * 0.52, 1.06),
                       (0.78, r1 * 1.04, 0.98), (1.0, r1, 0.9), (1.06, r1 * 0.9, 0.78)]:
        p = mix(el, wr, u)
        # slight muscle bulge on the upper side
        bul = 1 + 0.05 * gauss((u - 0.36) / 0.26)
        ring = p + np.outer(rr * bul * np.sin(a), x) + np.outer(rr * 0.94 * bul * np.cos(a), z)
        rings_.append(ring)
        lit = 0.72 + 0.24 * np.cos(a - 0.55)
        tones.append(val * lit[..., None] * mix(A([0.78, 0.74, 0.80])[None, :], A([1.13, 1.02, 0.88])[None, :],
                                                (0.4 + 0.6 * (0.5 + 0.5 * np.cos(a - 0.55)))[:, None]))
    m.rings(A(rings_), A(tones).reshape(-1, 3), "skin", 0.55, 0, tile=(0.5, 0.5))


def _skin_tone(t):
    return mix(A([0.80, 0.73, 0.76]), A([1.12, 1.01, 0.88]), np.clip(t, 0, 1))


def resting_hand(m, wrist):
    """His left hand rests on the table, fingers relaxed toward screen-left."""
    base = A(wrist)
    fwd = norm(A([-0.62, -0.10, 0.78]))
    side = norm(np.cross(Y, fwd))
    # back of the hand / palm block
    palm_c = base + fwd * 0.040 + A([0, -0.008, 0])
    with m.at(palm_c, np.stack([side, Y, fwd], 1).T):
        prof = [(-0.052, 0.014, 0.030), (-0.036, 0.032, 0.042), (-0.012, 0.040, 0.046),
                (0.014, 0.040, 0.040), (0.036, 0.034, 0.030)]
        m.lathe(O, prof, [0.78, 0.95, 1.02, 1.0, 0.88], "skin", 10, 0.62, 0, tile=(0.55, 0.35))
    # four fingers, slightly curled onto the cloth
    for i in range(4):
        off = (i - 1.5) * 0.019
        p0 = palm_c + fwd * 0.040 + side * off + A([0, 0.004, 0])
        spread = (i - 1.5) * 0.08
        dirf = norm(fwd + side * spread + A([0, 0, 0]))
        length = [0.058, 0.068, 0.066, 0.054][i]
        pts = [p0 - dirf * 0.012, p0 + dirf * length * 0.28 + [0, -0.002, 0],
               p0 + dirf * length * 0.58 + [0, -0.010, 0],
               p0 + dirf * length * 0.86 + [0, -0.020, 0],
               p0 + dirf * length * 1.02 + [0, -0.030, 0]]
        # keep tips above the tabletop
        pts = [A(p) * [1, 1, 1] for p in pts]
        for p in pts:
            if p[1] < 0.012:
                p[1] = 0.012
        r = [0.0118, 0.0124, 0.0118, 0.0104, 0.0074]
        shade = A([0.86, 1.0, 0.98, 0.9, 0.72])[:, None] * _skin_tone(0.95)
        m.tube(pts, r, shade, "skin", 7, 0.62, 0, tile=(0.34, 0.3))
    # thumb, tucked along the index side
    p0 = palm_c + fwd * 0.006 - side * 0.030 + A([0.0, 0.006, 0.0])
    tpts = [p0 - side * 0.012, p0 + fwd * 0.022 - side * 0.014 + [0, -0.004, 0],
            p0 + fwd * 0.048 - side * 0.010 + [0, -0.012, 0],
            p0 + fwd * 0.070 - side * 0.004 + [0, -0.020, 0]]
    for p in tpts:
        if p[1] < 0.013:
            p[1] = 0.013
    m.tube(tpts, [0.015, 0.0145, 0.0125, 0.0085], A([0.9, 1.0, 0.92, 0.74])[:, None] * _skin_tone(0.92),
           "skin", 8, 0.62, 0, tile=(0.32, 0.28))


def mug_hand(m, wrist):
    """His right hand wraps the stoneware mug from the screen-left side."""
    base = A(wrist)
    # palm / heel of the hand against the mug's left flank
    pc = A([MUG[0] - 0.046, 0.058, MUG[2] - 0.010])
    with m.at(pc, ry(-90) @ rx(90)):
        m.lathe(O, [(-0.040, 0.018, 0.030), (-0.020, 0.030, 0.040), (0.008, 0.038, 0.036),
                    (0.030, 0.032, 0.026), (0.046, 0.020, 0.016)],
                [0.78, 0.96, 1.04, 0.95, 0.8], "skin", 10, 0.62, 0, tile=(0.5, 0.4))
    # four fingers curled around the front of the mug
    heights = [0.084, 0.066, 0.049, 0.034]
    for i, hy in enumerate(heights):
        a0, a1 = -2.20 + i * 0.06, -0.42 - i * 0.08
        rr = MUG_R + 0.0085
        n = 6
        pts = []
        for k in range(n):
            th = a0 + (a1 - a0) * k / (n - 1)
            pts.append(A([MUG[0] + np.sin(th) * rr, hy + 0.0025 * np.sin(k * 0.9 + i), MUG[2] + np.cos(th) * rr]))
        rad = [0.0125, 0.013, 0.0126, 0.0118, 0.0104, 0.0078]
        shade = (A([0.88, 1.0, 1.0, 0.94, 0.84, 0.7])[:, None] * _skin_tone(0.94 - 0.05 * i))
        m.tube(pts, rad, shade, "skin", 7, 0.62, 0, tile=(0.32, 0.3))
    # thumb wraps the back-left side, over the top
    th_pts = []
    for k in range(4):
        th = -3.05 + 0.42 * k
        th_pts.append(A([MUG[0] + np.sin(th) * (MUG_R + 0.010), 0.075 + 0.004 * k,
                         MUG[2] + np.cos(th) * (MUG_R + 0.010)]))
    m.tube(th_pts, [0.015, 0.0148, 0.013, 0.009], A([0.9, 1.0, 0.94, 0.76])[:, None] * _skin_tone(0.95),
           "skin", 8, 0.62, 0, tile=(0.3, 0.28))


def mug(m):
    """Stoneware mug. Lathe profile + handle, textured 0..1 around."""
    x, y, z = MUG
    prof = [
        (0.000, 0.0385, 0.0385), (0.009, 0.0420, 0.0420), (0.035, 0.0455, 0.0455),
        (0.067, 0.0455, 0.0455), (0.093, 0.0435, 0.0435), (0.104, 0.0427, 0.0427),
        (0.106, 0.0402, 0.0402), (0.099, 0.0380, 0.0380),
    ]
    # rings() maps u around 0..1 so the painted mug map wraps once
    m.lathe([x, y, z], prof, [0.92, 1.0, 1.04, 1.04, 1.0, 1.02, 0.94, 0.58], "mug", 20, 0.6, 0)
    # tea surface
    m.lathe([x, y, z], [(0.095, 0.0375, 0.0375)], "3a1c0c", "flat", 18, 0.6, 0)
    # handle on the screen-right side
    hp = [
        (x + 0.040, 0.090, z + 0.000), (x + 0.068, 0.090, z + 0.006), (x + 0.084, 0.066, z + 0.008),
        (x + 0.074, 0.038, z + 0.006), (x + 0.048, 0.032, z + 0.000), (x + 0.032, 0.034, z - 0.004),
    ]
    m.tube(hp, [0.0078, 0.0088, 0.0088, 0.0082, 0.0078, 0.0068], "c98f5f", "ceramic", 8, 0.55, 0, tile=(0.25, 0.5))


def draw(m, t):
    # performance: a slow lift of the gaze from the mug to the snowy window
    turn = ease((t - 1.05) / 1.25)
    settle = ease((t - 2.6) / 1.6)
    nod = 0.022 * gauss((t - 3.75) / 0.36) + 0.012 * gauss((t - 3.5) / 0.30)
    blink = max(
        ease((t - 0.92) * 15) - ease((t - 0.92 - 0.10) * 9),
        ease((t - 3.28) * 15) - ease((t - 3.28 - 0.105) * 9),
        ease((t - 4.62) * 15) - ease((t - 4.62 - 0.10) * 9),
    )
    smile = 0.16 + 0.30 * turn - 0.10 * settle
    brow = 0.22 + 0.70 * gauss((t - 1.55) / 0.48) + 0.22 * turn
    breathe = 0.0035 * sin(t * 1.85) + 0.003 * sin(t * 0.9 + 0.5)
    H = A([-0.052 + 0.010 * turn, 0.565 + breathe - 0.006 * nod * 4.0, -0.288 + 0.006 * turn])
    yaw = -12.0 + 26.0 * turn + 1.2 * sin(t * 1.3)
    pitch = 9.5 - 12.5 * turn + 38.0 * nod + 1.1 * sin(t * 1.7 + 0.4)
    roll = -3.2 + 5.0 * turn + 0.8 * sin(t * 0.8)
    gaze = -8.0 + 19.0 * turn + 1.8 * sin(t * 1.1)
    look = -2.0 - 10.0 * turn

    with m.at(H, (ry(yaw) @ rz(roll) @ rx(pitch)) * 1.07):
        face(m, t, blink, smile, brow, gaze, look)
        hair(m, t)
    neck(m, H)
    torso(m, breathe)
    collar(m)

    # right arm (screen-left) holds the mug
    shR = A([-0.252, 0.330 + breathe, -0.310])
    elR = A([-0.240, 0.096, -0.215])
    wrR = A([-0.170, 0.074, -0.100])
    sleeve(m, shR, elR)
    forearm(m, elR, wrR)
    mug_hand(m, wrR)
    mug(m)

    # left arm (screen-right) rests on the table
    shL = A([0.150, 0.330 + breathe, -0.305])
    elL = A([0.190, 0.082, -0.198])
    wrL = A([0.112, 0.052, -0.090])
    sleeve(m, shL, elL)
    forearm(m, elL, wrL)
    resting_hand(m, wrL)
