"""The passenger. +Z is forward, Y is up. Coordinates relative to the rail."""

import jacket
import motion
import outfit
import tailoring
from body import rot_between
from model import A, O, Z, col, data, ease, mix, norm, np, pi, rx, ry, sin

head = dict(np.load(data / "renzo.npz"))
cap = dict(np.load(data / "hair.npz"))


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
    m.mesh(
        p.reshape(-1, 3)[cap["ids"]] * 0.001,
        cap["faces"],
        cap["uv"],
        c[cap["ids"], None] * [1.09, 1.09, 1.16],
        "locks",
        0.16,
        3,
    )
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
                [
                    (32, 70, 78),
                    (17, 87, 95),
                    (-3, 88, 99),
                    (-26, 76, 99),
                    (-45, 67, 84),
                    (-54, 64, 68),
                ],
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
                [
                    (33, 65, 83),
                    (53, 78, 68),
                    (69, 63, 48),
                    (78, 49, 11),
                    (78, 44, -18),
                    (70, 47, -41),
                ],
                [5, 15, 17, 14, 11, 2],
            ),
            (
                [(48, 53, 69), (66, 49, 49), (76, 29, 21), (77, 23, -4), (78, 33, -21)],
                [3, 9, 10, 8, 1],
            ),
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
        m.tube(
            p, A(rs) * 0.001, c, "locks", 6 if j < 5 else 5, 0.16, 3, tile=(0.48, 0.83), cap=False
        )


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
    m.mesh(
        unit * radii + z * Z,
        np.vstack(faces),
        np.zeros((len(unit), 2)),
        color,
        "flat",
        spec=tag,
        n=norm(unit / radii),
    )


def mouth(m, a):
    # Recessed mouth backing, upper dental arch, and tongue. The upper
    # arch stays in skull space and the tongue follows the hinge of the jaw.
    def strip(xs, depth, rows):
        x = np.linspace(-xs, xs, len(depth))
        p = np.array(
            [np.stack([x, y + k * x * x / 300, np.array(depth) + z], axis=1) for y, k, z, c in rows]
        )
        tint = np.array([col(c) for y, k, z, c in rows])[:, None, :]
        colors = tint * (1 - 0.44 * (x / xs) ** 2)[None, :, None]
        surface(m, p * 0.001, np.zeros((*p.shape[:2], 2)), colors.reshape(-1, 3), "flat", -4)

    strip(
        30,
        [69, 78, 81, 78, 69],
        [(-96, 1, -6, "210f12"), (-74, 1, 0, "291115"), (-54, 0, -1, "150c11")],
    )
    strip(20, [81, 86, 89, 90, 89, 86, 81], [(-73.6, 2, 0, "c79b75"), (-66, 1, -0.3, "78533a")])
    pivot = motion.rig.head["jaw"] / 1.055
    hinge = a["R"]["head"].T @ a["R"]["jaw"]
    with m.at(pivot - hinge @ pivot, hinge):
        strip(18, [78, 82, 84, 85, 84, 82, 78], [(-84, 0, 1, "401b19"), (-75, 1, 0, "863e35")])


def face(m, t, blink, smile, brow, gaze, look, S, R, a):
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
    if not a["rail"]:
        shapes = motion.rig.mouth
        # Pose the V3 mouth on its original vertices. A small mix of
        # independent lip motion lets the corners close before the jaw.
        p += (
            0.364 * a["talk"] * shapes["open"]
            + 0.38 * a["round"] * shapes["pursing"]
            + 0.21 * a["wide"] * shapes["parling"]
            + 0.065 * a["talk"] * shapes["part-later"]
        )
    tailoring.throat(m, d, p, S, R)
    mouth(m, a)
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


speech = np.load(data / "speech.npy")


def draw(m, t, studio=False):
    a = motion.cabin(t, speech) if studio else motion.ferry(t)
    S, C, R, P = a["S"], a["C"], a["R"], a["P"]
    with m.at(a["H"], R["head"] * 1.055):
        face(m, t, a["blink"], a["smile"], a["brow"], a["gaze"], a["look"], S, C, a)
    arms = {}
    for s, side in motion.SIDES:
        sh, el, w = [P[n + "." + side] for n in ("upperarm01", "lowerarm01", "wrist")]
        arms[s] = sleeve(s, sh, el, w, C, a["rail"])
    hands(m, a)
    jacket.jacket(m, S, C, arms, a["turn"], t, a)
    outfit.lower(m, a)
    return a


def sleeve(s, sh, e, w, C, rail):
    upper = norm(e - sh)
    lower = norm(w - e)
    n = 10
    a = np.arange(n) * 2 * pi / n
    cloth = []
    tones = []
    vs = []

    def section(p, dir, r, depth, v, val):
        if rail:
            x = norm(np.cross(dir, Z))
        else:
            # Parallel transport prevents a twisting cuff when the forearm
            # points straight ahead or crosses the old projection axis.
            x = rot_between(upper, dir) @ rot_between(-C[:, 1], upper) @ -C[:, 0]
        z = np.cross(x, dir)
        f = 1 + 0.044 * np.sin(5 * a + 14 * v) + 0.026 * np.cos(3 * a - 22 * v)
        ring = (
            p
            + np.outer(r * np.sin(a) * f, x)
            + np.outer(depth * np.cos(a) * f, z)
            + np.outer(0.006 * np.sin(a * 2 + v * 10), dir)
        )
        if rail:
            ring[:, 1] = np.maximum(0.001, ring[:, 1])
        cloth.append(ring)
        tones.append(
            val
            * (
                1
                + 0.043 * np.sin(a * 4 - v * 13)
                - 0.098 * (1 - np.cos(a))
                - 0.31 * ease((0.046 - ring[:, 1]) / 0.045) * rail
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
        (1.0, 0.016, 0.016, 0.34),
    ]:
        section(mix(e, w, u), lower, r, d, 0.464 - u * 0.456, val)
    return A(cloth), A(tones), A(vs)


def hands(m, a):
    R, P = a["R"], a["P"]
    b = motion.rig
    d = b.hands
    for s, side in motion.SIDES:
        q, _ = b.skin(R, P, d[side + "xyz"], d[side + "weight"])
        q = mix(P["wrist." + side], q, 0.84)
        if not a["rail"] and side == "L":
            # Keep the pads in contact with the enamel while pushing.
            cup = motion.mug(a["t"])
            radial = q[:, [0, 2]] - cup[[0, 2]]
            radius = np.linalg.norm(radial, axis=1)
            gap = radius.min() - 0.049
            hold = motion.smooth(a["t"], 9.14, 9.33) - motion.smooth(a["t"], 10.22, 10.36)
            if gap < 0.009:
                q[:, 2] += np.clip(gap, -0.006, 0.006) * hold
            q[:, 1] = np.maximum(q[:, 1], 0.7665)
        tint = d[side + "color"][:, None] * col("bb774b")
        if a["rail"] and s < 0:
            tint *= 0.68
        m.mesh(q, d[side + "faces"], d[side + "uv"] * 0.63, tint, "flesh", 0.72, 5)
    bone = "finger4-1.L"
    center = P[bone] + R[bone] @ d["ring"]
    axis = R[bone] @ norm(b.tail[bone] - b.head[bone])
    center = mix(P["wrist.L"], center, 0.84)
    m.tube(
        [center - axis * 0.0036, center + axis * 0.0036],
        0.0108,
        "dfb469",
        "metal",
        11,
        0.6,
        5,
        tile=(0.16, 0.08),
        cap=False,
    )
