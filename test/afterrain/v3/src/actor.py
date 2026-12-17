"""The passenger. +Z is forward, Y is up. Coordinates relative to the rail."""

import jacket
import tailoring

from model import A, O, Z, col, data, ease, mix, norm, np, pi, rx, ry, rz, sin

head = dict(np.load(data / "renzo.npz"))


def gauss(x):
    return np.exp(-x * x)


def surface(m, p, uv, c, tex, tag=0, smooth=0.48):
    p = A(p)
    rows, cols = p.shape[:2]
    i = np.arange(p.shape[0] * cols).reshape(rows, cols)[:-1, :-1].flatten()
    faces = np.stack([i, i + 1, i + 1 + cols, i + cols], 1)
    m.mesh(p.reshape(-1, 3), faces, A(uv).reshape(-1, 2), c, tex, smooth, tag)


def hair(m, t):
    # The first row follows the temple and wraps up and over the ear.
    line = A(
        [
            (0, 60, 98),
            (18, 64, 94),
            (37, 61, 83),
            (46, 56, 73),
            (53, 41, 60),
            (59, 38, 50),
            (68, 8, 32),
            (71, -20, 22),
            (74, -24, 13),
            (74, 4, 10),
            (74, 13, -5),
            (76, 6, -26),
            (68, -31, -44),
            (56, -52, -65),
            (29, -58, -86),
            (0, -65, -96),
        ]
    )
    root = np.r_[line[:0:-1] * [-1, 1, 1], line] * 1.0
    a = np.unwrap(np.arctan2(root[:, 0], root[:, 2]))
    root[:, 1] += 2 * np.sin(a * 4 + 0.3) - 3 * np.cos(7 * a) + 2 * np.cos(a)
    rng = np.random.default_rng(719)
    p = [root * [0.93, 1, 0.918], root]
    for i, (w, h, d, off) in enumerate(
        [
            (81, 59, 104, 0),
            (82, 79, 99, -3),
            (65, 106, 84, -9),
            (42, 118, 55, -11),
            (9, 122, 15, -7),
            (0, 123, 0, -9),
        ]
    ):
        ring = np.stack(
            [w * np.sin(a) + off, h + 9 * np.cos(a) - 6 * np.sin(3 * a), d * np.cos(a) - 7], 1
        )
        if i == 0:
            ring = mix(root, ring, 0.42) * [1.06, 1, 1.044]
        if i < 4:
            ring += rng.uniform(-2.3, 2.3, ring.shape)
        else:
            ring[:, 1] = h
        ring[-1] = ring[0]
        p.append(ring)
    p = A(p)
    v = [0.02, 0.04, 0.22, 0.38, 0.53, 0.69, 0.78, 0.84]
    u = np.stack(np.meshgrid(a / pi, v), 2)
    u[:, :, 0] += np.sin(u[:, :, 1] * 4 + u[:, :, 0] * 5) * 0.065
    c = A([0.43, 0.74, 0.94, 1.22, 1.24, 1.04, 1.0, 1.0]).repeat(len(a))
    surface(m, p * 0.001, u, c[:, None] * [1.09, 1.09, 1.16], "locks", 3, 0.16)
    # Waved locks in broad wedges. A slight lift in the breeze at the tips.
    for j, (pts, rs) in enumerate(
        [
            (
                [
                    (42, 59, 72),
                    (32, 91, 85),
                    (-9, 106, 86),
                    (-45, 93, 79),
                    (-58, 71, 61),
                    (-63, 49, 54),
                ],
                [7, 21, 26, 20, 14, 2],
            ),
            (
                [(32, 70, 78), (17, 87, 95), (-3, 88, 99), (-26, 76, 99), (-45, 67, 84), (-54, 64, 68)],
                [7, 12, 14, 13, 10, 3],
            ),
            (
                [(0, 86, 97), (-25, 82, 98), (-40, 65, 92), (-44, 46, 86), (-56, 35, 70)],
                [8, 9, 11, 7, 0.3],
            ),
            (
                [
                    (-35, 82, 85),
                    (-58, 81, 73),
                    (-68, 61, 54),
                    (-75, 46, 30),
                    (-79, 41, 8),
                    (-78, 54, -18),
                ],
                [6, 13, 17, 13, 9, 0.5],
            ),
            (
                [(33, 65, 83), (53, 78, 68), (69, 63, 48), (78, 49, 11), (78, 44, -18), (70, 47, -41)],
                [5, 15, 17, 14, 11, 2],
            ),
            ([(48, 53, 69), (66, 49, 49), (76, 29, 21), (77, 23, -4), (78, 33, -21)], [3, 9, 10, 8, 1]),
            (
                [(-49, 55, 70), (-63, 52, 55), (-74, 36, 33), (-77, 20, 11), (-81, 22, -16)],
                [3, 11, 10, 8, 1],
            ),
            ([(-62, 18, -45), (-70, -8, -47), (-66, -36, -52), (-56, -49, -56)], [7, 12, 9, 2]),
            ([(62, 18, -45), (70, -8, -47), (66, -36, -52), (56, -49, -56)], [7, 12, 9, 2]),
        ]
    ):
        p = A(pts) * 0.001
        if j < 4:
            p[:, 1] = 0.073 + (p[:, 1] - 0.073) * 0.81
            p[:, 1] += 0.008
            rs = A(rs) * 0.89
        p[-1] += 0.003 * sin(t * 4.8 + j) * A([0.7, 1, 0.4])
        c = np.linspace(1.33, 0.76, len(pts))[:, None] * [1, 1.04, 1.12]
        m.tube(p, A(rs) * 0.001, c, "locks", 6 if j < 5 else 5, 0.16, 3, tile=(0.48, 0.83))


def dome(m, z, radii, color, sides, angles, tag=5):
    # Concentric rings on the exposed part of the ellipsoid, with analytic
    # normals. The iris, pupil and catchlight turn with the original gaze.
    theta = 2 * pi * np.arange(sides) / sides
    phi = np.radians(angles)[:, None]
    x = np.cos(theta) * np.sin(phi)
    y = np.sin(theta) * np.sin(phi)
    rings = np.stack([x, y, np.broadcast_to(np.cos(phi), x.shape)], axis=-1)
    unit = np.vstack([Z, rings.reshape(-1, 3)])
    ids = np.arange(1, len(unit)).reshape(-1, sides)
    adjacent = np.roll(ids, -1, axis=1)
    faces = [np.stack([ids[0] * 0, ids[0], adjacent[0]], axis=1)]
    for i, j, k, l in zip(ids, ids[1:], adjacent[1:], adjacent):
        faces.extend([np.stack([i, j, k], axis=1), np.stack([i, k, l], axis=1)])
    m.mesh(unit * radii + z * Z, np.vstack(faces), np.zeros((len(unit), 2)),
           color, "flat", spec=tag, n=norm(unit / radii))


def face(m, t, blink, smile, brow, gaze, look, S, R):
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
    p[:, 0] *= 1 + 0.093 * gauss((y + 0.077) / 0.026) * ease((z + 0.011) / 0.069)
    p[:, 2] -= 0.006 * ease((z - 0.094) / 0.018) * gauss((y + 0.04) / 0.021)
    p[:, 1] += 0.005 * ease((-y - 0.078) / 0.035)
    p[:, 0] *= 1 + 0.052 * gauss((y + 0.003) / 0.016) * ease((z - 0.045) / 0.021)
    p[:, 1] += (
        0.003
        * brow
        * gauss((y - 0.017) / 0.014)
        * gauss((x + 0.031) / 0.022)
        * ease((z - 0.05) / 0.018)
    )
    p[:, 0] *= 1 + 0.066 * ease((abs(x) - 0.066) / 0.015)
    tailoring.throat(m, d, p, S, R)
    hair(m, t)
    for s in [-1, 1]:
        center = d["eye"] * [1.052 * s, 1, 1] + [0, -0.0014, 0.0001 - 0.002 * blink]
        with m.at(center):
            dome(m, 0, [0.0169, 0.0146, 0.0154], "967560", 12, [22, 43, 66, 104])
            with m.at(O, ry(gaze + 10 * s) @ rx(-look)):
                dome(m, 0.01375, [0.0074, 0.0067, 0.00206], "40251a", 12, [45, 90])
                dome(m, 0.01525, [0.0045, 0.004, 0.00094], "170f10", 10, [45, 90])
                with m.at([-0.0023, 0.0023, 0.01594]):
                    dome(m, 0, 0.00083, "d3aa79", 8, [90], tag=-1)


def draw(m, t):
    turn = ease((t - 1.52) / 1.02)
    react = ease((t - 2.64) / 0.91)
    nod = 0.074 * gauss((t - 4.13) / 0.26)
    blink = max(ease((t - b) * 16) - ease((t - b - 0.099) * 9) for b in (1.6, 4.02))
    smile = 0.027 + 0.433 * react + 0.116 * gauss((t - 3.57) / 0.47) - 0.153 * ease((t - 4.3) / 1.1)
    brow = 0.19 + 0.92 * gauss((t - 2.79) / 0.39) + 0.18 * react
    breathe = 0.005 * sin(t * 2.1) + 0.005 * gauss((t - 2.21) / 0.53) - 0.003 * gauss((t - 4.27) / 0.33)
    H = A([0.009 - 0.029 * turn, 0.506 + breathe - 0.007 * turn - 0.1 * nod, -0.049 + 0.022 * turn])
    yaw = 39 - 33 * turn + 1.8 * sin(t * 2) - 3 * ease((t - 4.42) / 1.23)
    pitch = -2 + 4 * turn + nod * 97 + 2 * sin(t * 2.5)
    roll = -6 + 13 * turn - 4 * ease((t - 3.47) / 0.6)
    gaze = (
        -1.0
        - 20 * ease((t - 1.39) / 0.13)
        + (15 + 1.44 * (t - 3)) * turn
        + 2.1 * ease((t - 4.42) / 1.23)
    )
    S = A([-0.037 + 0.011 * turn, 0.278 + breathe, -0.167 + 0.021 * turn])
    R = ry(19 - 12 * turn) @ rz(-5 + 3 * turn)
    with m.at(H, (ry(yaw) @ rz(roll) @ rx(pitch)) * 1.055):
        face(m, t, blink, smile, brow, gaze, pitch - 2, S, R)

    arms = {}
    for s in [-1, 1]:
        sh = S + R @ [0.186 * s, -0.022, -0.01]
        if s < 0:
            e = A([-0.245, 0.063, 0.055])
            w = A([0.069, 0.056, 0.056])
        else:
            e = A([0.195, 0.054, 0.044])
            w = A([-0.05 - 0.007 * turn, 0.171 + 0.005 * gauss((t - 2.38) / 0.28), 0.098])
        arms[s] = sleeve(s, sh, e, w)
        if s == 1:
            drape(m, w, t)
        else:
            m.tube(
                [w, w + [0.036, 0.003, -0.01], w + [0.076, 0.008, -0.03], w + [0.093, 0.035, -0.067]],
                [0.032, 0.039, 0.032, 0.009],
                "82452b",
                "flesh",
                6,
                0.39,
                5,
            )
    jacket.jacket(m, S, R, arms, turn, t)


def sleeve(s, sh, e, w):
    upper = norm(e - sh)
    lower = norm(w - e)
    n = 10
    a = np.arange(n) * 2 * pi / n
    cloth = []
    tones = []
    vs = []

    def section(p, dir, r, depth, v, val):
        x = norm(np.cross(dir, Z))
        z = np.cross(x, dir)
        f = 1 + 0.044 * np.sin(5 * a + 14 * v) + 0.026 * np.cos(3 * a - 22 * v)
        ring = (
            p
            + np.outer(r * np.sin(a) * f, x)
            + np.outer(depth * np.cos(a) * f, z)
            + np.outer(0.006 * np.sin(a * 2 + v * 10), dir)
        )
        ring[:, 1] = np.maximum(0.001, ring[:, 1])
        cloth.append(ring)
        tones.append(
            val
            * (
                1
                + 0.043 * np.sin(a * 4 - v * 13)
                - 0.098 * (1 - np.cos(a))
                - 0.31 * ease((0.046 - ring[:, 1]) / 0.045)
            )
        )
        vs.append(v)

    for u, r, d, val in [
        (0.326, 0.078, 0.079, 1.01),
        (0.596, 0.073, 0.074, 0.96),
        (0.79, 0.073, 0.078, 0.87),
    ]:
        section(mix(sh, e, u), upper, r, d, 0.907 - 0.436 * u, val)
    section(mix(sh, e, 0.96), norm(0.84 * upper + 0.45 * lower), 0.079, 0.073, 0.503, 0.88)
    section(mix(e, w, 0.045), norm(0.43 * upper + 0.85 * lower), 0.079, 0.074, 0.463, 0.9)
    for u, r, d, val in [
        (0.174, 0.078, 0.073, 0.97),
        (0.407, 0.073, 0.068, 1.02),
        (0.70, 0.062, 0.061, 0.99),
        (0.804, 0.063, 0.055, 0.97),
        (0.832, 0.054, 0.055, 0.78),
        (0.851, 0.058, 0.053, 0.93),
        (0.993, 0.051, 0.047, 0.88),
        (1.0, 0.033, 0.033, 0.58),
    ]:
        section(mix(e, w, u), lower, r, d, 0.464 - u * 0.456, val)
    return A(cloth), A(tones), A(vs)


def drape(m, w, t):
    # Roll the palm over the edge of the opposite sleeve. The finger bases
    # share the last cross section of the palm.
    spread = norm(A([-0.749, 0.56, -0.36]))
    back = norm(A([-0.13, 0.577, 0.81]))
    K = w + [-0.067, -0.03, 0.031]
    a = np.arange(12) * pi / 6
    rings = []
    tones = []
    for u, r, d, h, val in [
        (-0.2, 0.027, 0.019, 0, 0.53),
        (0.04, 0.033, 0.023, 0, 0.76),
        (0.4, 0.042, 0.026, 0.003, 1),
        (0.85, 0.044, 0.021, 0.002, 0.98),
        (1, 0.042, 0.017, 0, 1),
        (1.12, 0.036, 0.008, -0.003, 0.89),
    ]:
        side = norm(mix([0.09, 0.68, -0.74], spread, ease(u)))
        rings.append(mix(w, K, u) + np.outer(r * np.sin(a), side) + np.outer(d * np.cos(a) + h, back))
        tones.append(val * (0.855 + 0.145 * np.cos(a)))
    flesh = col("ba7547")
    m.rings(A(rings), A(tones).reshape(-1, 1) * flesh, "flesh", 0.72, 5, tile=(0.8, 0.42))
    for i in range(4):
        p = K + spread * (i - 1.5) * 0.020
        length = [0.052, 0.065, 0.070, 0.062][i]
        flex = (
            0.008 * gauss((t - 2.44 - i * 0.105) / 0.28)
            + 0.002 * sin(t * 3 + i * 0.8)
            + 0.012 * (i / 3) ** 4 * gauss((t - 4.08) / 0.15)
        )
        delta = 0.008 * i
        pts = [
            p + [0.014, 0.008, -0.004],
            p,
            p + [-0.014, -0.24 * length, 0.008 + 0.55 * delta],
            p + [-0.024 - 0.002 * i, -0.59 * length, 0.009 + delta + flex],
            p + [-0.026 - 0.003 * i, -0.84 * length, 0.003 + delta + flex],
            p + [-0.025 - 0.004 * i, -0.94 * length, -0.002 + delta + flex],
            p + [-0.024 - 0.004 * i, -0.98 * length, -0.007 + delta + flex],
        ]
        with m.at(mix(pts[3], pts[4], 0.74) + [0, -0.003, 0.0081], rz(-11) @ rx(22)):
            m.ball(O, [0.0057, 0.0064, 0.0016], flesh * [1.048, 1.097, 1.19], "flesh", 5, 0.8, 5)
        r = A([0.011, 0.0121, 0.011, 0.0106, 0.0092, 0.0072, 0.0032]) * (0.84 if i == 0 else 1.0)
        shades = A([0.98, 1, 0.936, 0.99, 0.94, 0.8, 0.67])[:, None] * flesh * (0.903 + 0.037 * i)
        m.tube(pts, r, shades, "flesh", 6, 0.61, 5, tile=(0.4, 0.44), ref=Z)
        if i == 1:
            m.tube(
                [mix(p, pts[2], 0.56), mix(p, pts[2], 0.97)],
                0.0126,
                "d5ac65",
                "metal",
                9,
                0.21,
                5,
                tile=(0.16, 0.08),
            )

    m.tube(
        [
            w + [-0.017, 0.007, -0.012],
            w + [-0.034, 0.008, -0.019],
            w + [-0.057, 0.004, -0.02],
            w + [-0.077, -0.003, -0.02],
            w + [-0.085, -0.016, -0.021],
        ],
        [0.018, 0.018, 0.015, 0.012, 0.007],
        flesh * 0.90,
        "flesh",
        6,
        0.55,
        5,
        tile=(0.33, 0.33),
    )
