"""Continuous waxed coat, from the ribbed collar to both cuffs.

The landmarks run across the front, over the shoulder and in to centre
back. Each arm shares a loop with the yoke, closing underneath at the
underarm. The lower sleeves bend over the rail in world space.
"""

from model import A, data, ease, mix, np, pi, sin
from tailoring import N, cs, join, knit, neckband, sn

pattern = dict(np.load(data / "coat.npz"))

# Each half section is specified in mm in the moving shoulder frame.
# Extra points in front allow the fold rising from the arm to taper off
# before reaching the top of the shoulder.
LANDMARKS = [
    # Clavicle and trapezius
    [
        (0, 12, 144),
        (24, 14, 142),
        (46, 19, 137),
        (66, 25, 127),
        (85, 31, 116),
        (99, 36, 107),
        (111, 40, 96),
        (123, 44, 84),
        (136, 47, 68),
        (146, 49, 52),
        (153, 50, 35),
        (155, 50, 16),
        (154, 49, -4),
        (148, 50, -23),
        (137, 53, -40),
        (123, 57, -52),
        (106, 61, -61),
        (88, 65, -67),
        (68, 68, -71),
        (46, 71, -74),
        (23, 73, -76),
        (0, 74, -77),
    ],
    # Across the top of the arm
    [
        (0, -6, 150),
        (29, -4, 148),
        (56, -1, 143),
        (81, 5, 134),
        (104, 10, 123),
        (123, 14, 113),
        (140, 17, 103),
        (157, 21, 94),
        (175, 25, 82),
        (192, 27, 67),
        (206, 29, 47),
        (214, 29, 21),
        (213, 28, -7),
        (204, 25, -32),
        (185, 24, -57),
        (167, 26, -75),
        (143, 30, -89),
        (116, 34, -100),
        (87, 38, -107),
        (58, 40, -111),
        (29, 42, -114),
        (0, 43, -115),
    ],
    # Deltoid
    [
        (0, -34, 153),
        (31, -34, 150),
        (62, -31, 146),
        (90, -27, 140),
        (115, -23, 131),
        (132, -20, 122),
        (146, -18, 114),
        (166, -14, 111),
        (189, -10, 109),
        (214, -6, 98),
        (236, -3, 75),
        (248, -4, 44),
        (248, -8, 11),
        (237, -12, -28),
        (213, -16, -56),
        (186, -17, -81),
        (161, -16, -103),
        (131, -14, -116),
        (98, -12, -125),
        (65, -10, -130),
        (32, -9, -132),
        (0, -9, -134),
    ],
    # Pinch where the upper arm leaves the chest
    [
        (0, -81, 143),
        (29, -82, 143),
        (58, -84, 142),
        (87, -85, 138),
        (113, -84, 131),
        (129, -82, 119),
        (141, -78, 98),
        (168, -62, 129),
        (207, -56, 129),
        (243, -53, 111),
        (261, -61, 82),
        (261, -84, 43),
        (240, -107, 6),
        (209, -118, -13),
        (168, -115, -14),
        (171, -108, -71),
        (157, -102, -107),
        (129, -96, -125),
        (96, -94, -136),
        (64, -92, -143),
        (31, -91, -147),
        (0, -91, -148),
    ],
]

FRONT = [
    # Chest print, with the roll of the lapel just outside the knit.
    [0, 0.035, 0.074, 0.113, 0.149, 0.181, 0.2, 0.219, 0.238, 0.264, 0.306, 0.35],
    [0, 0.068, 0.127, 0.183, 0.235, 0.274, 0.316, 0.36, 0.404, 0.45, 0.487, 0.49],
    [0, 0.076, 0.15, 0.22, 0.285, 0.34, 0.387, 0.43, 0.46, 0.482, 0.49, 0.49],
    [0, 0.08, 0.16, 0.234, 0.305, 0.36, 0.407, 0.452, 0.48, 0.49, 0.49, 0.49],
    [0, 0.08, 0.16, 0.239, 0.306, 0.36, 0.413, 0.458, 0.48, 0.49, 0.49, 0.49],
]

HEIGHT = [
    [0.818, 0.836, 0.88, 0.928, 0.96, 0.982, 0.987, 0.99, 0.99, 0.99, 0.99, 0.99],
    [0.797, 0.804, 0.82, 0.84, 0.866, 0.884, 0.9, 0.916, 0.938, 0.953, 0.966, 0.98],
    [0.748, 0.75, 0.76, 0.774, 0.79, 0.802, 0.82, 0.835, 0.86, 0.89, 0.91, 0.93],
    [0.65, 0.654, 0.66, 0.671, 0.685, 0.696, 0.71, 0.724, 0.736, 0.75, 0.78, 0.79],
    [0.47, 0.47, 0.47, 0.47, 0.47, 0.48, 0.5, 0.51, 0.51, 0.53, 0.56, 0.59],
]


def shape(p, faces):
    # A single Catmull-Clark pass rounding the caps. The neckline, cuff
    # openings and hem keep their exact boundaries. Fade the smoothing
    # before the elbows to retain the established angular silhouette.
    facepoints = p[faces].mean(axis=1)
    pairs = np.stack([faces, np.roll(faces, -1, axis=1)], axis=2).reshape(-1, 2)
    edges, inv, count = np.unique(
        np.sort(pairs, axis=1), axis=0, return_inverse=True, return_counts=True
    )
    degree = np.bincount(faces.ravel())[:, None]
    mid = p[edges].mean(axis=1)
    adj = np.zeros_like(mid)
    np.add.at(adj, inv, facepoints.repeat(4, axis=0))
    edgepoints = mix(mid, adj / count[:, None], 0.5)
    edgepoints[count == 1] = mid[count == 1]
    avg = np.zeros_like(p)
    np.add.at(avg, faces.ravel(), facepoints.repeat(4, axis=0) + 2 * mid[inv])
    rounded = p + (avg / degree - 3 * p) / degree
    rounded[edges[count == 1]] = p[edges[count == 1]]
    amount = ease((p[:, 1] + 169.0) / 114.0)
    pos = mix(p, rounded, amount[:, None])
    edgepoints = mix(mid, edgepoints, amount[edges].mean(axis=1)[:, None])
    # Keep one fixed set of samples from the smoothed control mesh.
    # Both sleeves and the chest use the same topology in every pose.
    return np.concatenate([pos, edgepoints, facepoints])[pattern["ids"]]


def quarter(p):
    # Face-varying artwork stays on the cloth through the armhole.
    middle = 0.5 * (p + np.roll(p, -1, axis=1))
    centre = np.broadcast_to(p.mean(axis=1, keepdims=True), p.shape)
    return np.stack([p, middle, centre, np.roll(middle, 1, axis=1)], axis=2).reshape(
        -1, 4, p.shape[2]
    )


class Coat:
    def __init__(self):
        self.geometry = []
        self.print_uv = []
        self.weave = []
        self.blend = []
        self.faces = []

    def add(self, xyz, u, v, a, b, tint, blend):
        start = len(self.geometry)
        self.geometry.extend(xyz)
        self.print_uv.extend(np.stack(np.broadcast_arrays(u, v), axis=-1))
        self.weave.extend(np.stack(np.broadcast_arrays(a, b, tint), axis=-1))
        self.blend.extend(7 + 0.4 * np.broadcast_to(blend, (len(xyz),)))
        return start + np.arange(len(xyz))

    def link(self, upper, lower, flip=False):
        faces = join(upper, lower)
        self.faces.extend(faces if flip else faces[:, ::-1])

    def draw(self, m, action):
        f = A(self.faces)
        p = A(self.geometry)
        # The sleeve chart closes on the inside of the bent elbow.
        # Unwrap by face so the seam doesn't streak across a whole quad.
        uv = A(self.weave)[f].copy()
        u = uv[:, :, 0]
        u -= np.round(u - u[:, 0:1])
        uv = quarter(uv)
        corner = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])
        # Keep the printed artwork aligned to the chest on the same
        # smoothed surface. Store the two charts as corner and vertex data.
        packed = np.column_stack([p, self.print_uv, self.blend])
        xyz = shape(packed, f)
        if not action["rail"]:
            # Compress the bent sleeve onto the table before calculating
            # normals. One displacement per shared vertex keeps the cuff closed.
            world = xyz[:, :3] * 0.001 @ m.rot.T + m.pos
            on = ease((world[:, 0] - 0.261) / 0.027) * ease((world[:, 2] + 0.32) / 0.024)
            world[:, 1] += on * np.maximum(0, 0.768 - world[:, 1])
            xyz[:, :3] = 1000 * (world - m.pos) @ m.rot
        m.mesh(
            xyz[:, :3] * 0.001,
            pattern["faces"],
            np.clip(xyz[:, 3:5], [0.012, -0.68], 0.99),
            corner.reshape(-1, 3)[pattern["weave"]],
            "shell",
            0.62,
            xyz[:, 5],
        )


def lamp(row, j, side, turn):
    # Two painted light patterns in the coordinates of the moving coat.
    # The turn carries the jaw shadow from the far lapel into the bib.
    u = j * side
    away = [0.25, 0.186, 0.072, 0.016, 0.0][row] * np.exp(-(((u - 5.8 + row * 0.53) / 3.5) ** 2))
    front = [0.174, 0.142, 0.062, 0.018, 0.0][row] * np.exp(-(((u - 2.6 + row * 0.28) / 4.7) ** 2))
    amber = [0.04, 0.10, 0.14, 0.095, 0.018][row] * np.exp(-(((u + 8.7) / 2.92) ** 2))
    return 1.0 - mix(away, front, turn) + amber


def jacket(m, S, R, arms, turn, t, action):
    with m.at(S, R):
        knit(m)
        coat = Coat()
        idx = np.arange(N)
        j = np.minimum(idx, N - idx)
        side = np.where(idx < N // 2, 1, -1)
        # Establish the sleeve coordinates before fitting the shoulders.
        # Their first sections provide a moving target for the armholes.
        sections = {}
        for s in [-1, 1]:
            cloth, tones, vs = arms[s]
            order = (-(np.arange(10) - 1) * s) % 10
            sections[s] = ((cloth[:, order] - S) @ R * 1000, tones[:, order], vs)
        last = None
        for row in range(5):
            if row == 0:
                p = neckband(4)
            else:
                p = A(LANDMARKS[row - 1], float)[j]
                p[:, 0] *= side
                p[:, 0] -= 6 * (1 - row / 4.0)
                p[:, 1] += 1.6 * np.sin(4 * idx * 2 * pi / N + 0.5 * row) + 0.9 * np.sin(
                    9 * idx * 2 * pi / N
                )
                p[:, 2] += [0, 7, 6, 2, 0][row] * np.exp(-(((j - 4.3) / 1.45) ** 2))
                p[:, 2] += 2.2 * np.cos(5 * idx * 2 * pi / N + 0.8 * row)
                lift = [0, 9, 19, 19, 7][row]
                p[:, 1] += lift * (0.25 + 0.75 * ease((j - 2.0) / 6.0))
                p[:, 0] -= side * ease((j - 4) / 5.0) * [0, 1, 7, 6, 3][row]
                p[:, 0] -= [0, 0, 0, 3, 6][row] * side * np.exp(-(((j - 10.0) / 2.6) ** 2))
                # Shallow ridge of the deltoid and the pull into the armpit.
                p[:, 2] += [0.0, 3.0, 5.0, 7.0, 4.0][row] * np.exp(-(((j - 8.0) / 2.0) ** 2))
                p[:, 2] -= [0.0, 0.0, 1.0, 6.0, 7.0][row] * np.exp(-(((j - 6.1) / 1.0) ** 2))
                p[:, 2] += [0.0, 0.0, 2.0, 7.0, 11.0][row] * np.exp(-(((j - 7.32) / 1.41) ** 2))
                p[:, 1] += [0.0, 0.0, 0.0, 2.0, 6.0][row] * np.exp(-(((j - 7.5) / 1.37) ** 2))
                for s in [-1, 1]:
                    zone = np.arange(6, 15) * s
                    # Elbows are planted on the rail. Lean forward into the
                    # near sleeve and protract the far shoulder during the turn.
                    trace = sections[s][0][0, :9] - A(LANDMARKS[-1][6:15]) * [s, 1, 1]
                    fade = A([0.03, 0.16, 0.44, 0.72, 0.9, 1.0, 0.89, 0.58, 0.17])
                    p[zone] += trace * fade[:, None] * (row / 4) ** 2 * 0.83
                    p[zone, 1] += s * (2.4 * sin(pi * turn) + 1.05 * sin(t * 2.1)) * (row / 4)
            u = 0.5 + side * np.take(FRONT[row], np.minimum(j, 11))
            v = np.take(HEIGHT[row], np.minimum(j, 11))
            a = 0.5 - side * (j - 7) * 0.1
            b = [1.40, 1.22, 1.05, 0.89, 0.752][row] - 0.012 * (j - 7)
            blend = ease(
                (j - ([5.0, 5.0, 5.35, 5.55, 5.4][row])) / [4.0, 4.0, 3.1, 2.45, 1.85][row]
            )
            tint = [0.78, 1.015, 1.059, 1.02, 0.986][row] * (1 - 0.07 * np.abs(sn) ** 3)
            tint -= [0.07, 0.054, 0.019, 0.124, 0.449][row] * np.exp(-(((j - 6) / 0.87) ** 2))
            tint += [0.0, 0.0, 0.0, 0.032, 0.084][row] * np.exp(-(((j - 7.58) / 1.16) ** 2))
            tint -= 0.155 * ease((row - 2) / 2.0) * np.exp(-(((j - 14.0) / 1.8) ** 2))
            tint -= 0.104 * np.exp(-((j / 4.0) ** 2)) * (1 - row * 0.25)
            tint *= lamp(row, j, side, turn)
            ring = coat.add(p, u, v, a, b, tint, blend)
            if last is not None:
                coat.link(last, ring)
            last = ring
            if row == 0:
                # The folded coat edge rises around the knit at the sides
                # and falls open at the front, just outside the placket.
                lapel = ease((j - 1.85) / 3.0) * (1.0 - 0.45 * ease((j - 10.0) / 8.0))
                for width, lift, shift, value in [
                    (3.0, 6.0, 0.003, 0.95),
                    (10.0, 8.5, 0.019, 1.14),
                ]:
                    q = p + np.stack([sn * width, lapel * lift, cs * width], 1) * lapel[:, None]
                    q += (
                        (0.08 + 0.07 * (width > 4))
                        * (1.0 - lapel)[:, None]
                        * (A(LANDMARKS[0])[j] * np.stack([side, 1 + 0 * side, 1 + 0 * side], 1) - p)
                    )
                    fold = coat.add(
                        q,
                        u + shift * side * lapel,
                        v - shift * 0.25,
                        a,
                        b - 0.003 * width,
                        tint * value,
                        blend,
                    )
                    coat.link(last, fold)
                    last = fold

        # Split the wide yoke into two arms and the trunk. All three live
        # in one indexed mesh and share both edges of each armpit.
        inner = {}
        for s in [-1, 1]:
            arm, tones, vs = sections[s]
            crease = mix([134 * s, -113, 41], arm[0, -1], 0.29)
            inner[s] = coat.add(
                [crease], [0.5 + s * 0.483], [0.42], [0.5 + s * 0.2], [0.752], [0.45], 1.0
            )
            loop = np.r_[last[s * np.arange(6, 15)], inner[s]]
            a = 0.5 - s * (np.arange(10) - 1) * 0.1
            # Ease from the forward fall of the coat into the original
            # bends of the elbow and cuff.
            top = A(coat.geometry)[loop]
            for k in range(1, len(arm)):
                xyz, tint, v = arm[k], tones[k], vs[k]
                if k == 1:
                    bend = mix(top, xyz, 0.41)
                    bend[0:3, 2] += [2, 1, 0]
                    bend[1:5, 0] += s * A([1, 1, 1, 1])
                    bend[1:4, 1] += [1, 5, 2]
                    val = mix(A(coat.weave)[loop, 2], tint, 0.61)
                    val[:3] *= [0.90, 0.985, 1.008]
                    new = coat.add(bend, 0.5 + a * 0, a * 0, a, 0.691, val, 1.0)
                    coat.link(loop, new, s < 0)
                    loop = new
                new = coat.add(xyz, 0.5 + a * 0, a * 0, a, v, tint, 1.0)
                coat.link(loop, new, s < 0)
                loop = new

        # Trunk beneath the arms.
        loop = np.r_[last[:7], inner[1], last[14:29], inner[-1], last[36:]]
        k = np.arange(len(loop))
        j = np.minimum(k, len(loop) - k)
        side = np.where(k < len(loop) // 2, 1, -1)
        angle = np.take(
            np.radians([0, 8, 16, 24, 33, 43, 55, 71, 92, 111, 124, 137, 148, 159, 170, 180]), j
        )
        for y, w, d, z, v, tint in [
            (-137, 180, 140, -12, 0.301, 0.79),
            (-186, 194, 138, -33, 0.16, 0.61),
            (-245, 196, 135, -61, 0.04, 0.55),
            (-460, 180, 132, -190, 0.01, 0.43),
        ]:
            p = np.stack(
                [w * side * np.sin(angle), y + np.sin(5 * angle) * 2, z + d * np.cos(angle)], axis=1
            )
            # Fit the bottom of the coat around the animated hip line. The
            # front bunches above the thigh on sitting while the tails hang.
            if not action["rail"]:
                H = action["P"]["root"]
                pelvis = action["R"]["root"]
                seated = action["sit"]
                khem = ease((-y - 91) / 369)
                front = ease((np.cos(angle) + 0.48) / 1.21)
                seam = np.stack(
                    [
                        0.199 * side * np.sin(angle),
                        0.007 + front * (0.026 + 0.113 * seated) + 0.004 * np.cos(5 * angle),
                        0.059 + 0.145 * np.cos(angle),
                    ],
                    axis=1,
                )
                hem = ((H - S) + seam @ pelvis.T) @ R * 1000
                p[:, 2] -= z
                p += khem * (
                    hem
                    - np.stack(
                        [
                            180 * side * np.sin(angle),
                            -460 + np.sin(5 * angle) * 2,
                            132 * np.cos(angle),
                        ],
                        axis=1,
                    )
                )
                p[:, 1] += 14 * seated * khem * (1 - khem) * np.sin(9 * angle)
                tint += 0.49 * khem
                if y == -460:
                    v = -0.64
            u = 0.5 + side * np.minimum(0.488, 0.56 * np.sin(np.minimum(angle, pi / 2)))
            shade = tint * (1 - 0.32 * np.sin(angle) ** 4)
            new = coat.add(
                p, u, 0 * u + v, 0.5 - side * (j - 7) * 0.1, v, shade, ease((j - 5.5) / 2.0)
            )
            coat.link(loop, new)
            loop = new
        coat.draw(m, action)
