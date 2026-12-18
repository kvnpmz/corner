from players import *

navy = A([0.094, 0.145, 0.246])
lapel = A([0.18, 0.25, 0.37])
gold = [1, 0.738, 0.255]


def ring(b, P, R):
    a, v = np.meshgrid(np.linspace(0, 2 * pi, 33), np.linspace(0, 2 * pi, 9))
    n = np.stack([np.sin(a) * np.cos(v), np.cos(a) * np.cos(v), np.sin(v)], 2)
    q = np.stack([np.sin(a), np.cos(a), np.zeros_like(a)], 2) * 0.015 + n * 0.00265
    b.grid(q @ R.T + P, gold, m=7, n=n @ R.T)
    a = np.linspace(0, 2 * pi, 9)
    q = A(
        [
            np.stack((r * np.sin(a), a * 0 + y, r * np.cos(a)), 1)
            for y, r in [(0.015, 0.003), (0.023, 0.009), (0.026, 0.005), (0.0261, 0)]
        ]
    )
    for i in range(8):
        for j in range(3):
            b.grid(
                q[j : j + 2, i : i + 2] @ R.T + P,
                [[0.65, 0.84, 1], [1, 0.986, 0.955], [0.43, 0.72, 0.85]][(i + j) % 3],
                m=7,
            )
    for i in (-1, 1):
        tube(b, [P + R @ [0.004 * i, 0.014, 0], P + R @ [0.008 * i, 0.024, 0]], 0.0015, gold, m=7, res=6)


def hand(b, W, R, color, style="loose", side=1):
    def tr(p):
        return A(p) @ R.T + W

    ball(b, W, [0.029, 0.034, 0.026], color, "hide", res=6, R=R)
    ball(b, tr([0, 0.04, 0]), [0.04, 0.052, 0.022], color, "hide", res=8, R=R)
    for i in range(4):
        x = (i - 1.5) * 0.017 * side
        l = [0.073, 0.078, 0.072, 0.059][i]
        curl = {"grip": 1.45, "loose": 0.55, "touch": 0.27, "wave": 0.13, "pinch": 0.42 if i == 0 else 1.56}[
            style
        ]
        pts = [tr([x, 0.058, 0])]
        for j in range(3):
            ang = curl * (0.25 + j * 0.92)
            pts.append(
                pts[-1]
                + R
                @ A(
                    [
                        x * (0.24 if style == "wave" else 0.11),
                        l * [0.46, 0.31, 0.23][j] * cos(ang),
                        l * [0.46, 0.31, 0.23][j] * sin(ang),
                    ]
                )
            )
        if style == "pinch":
            pts = [pt + R @ [0, 0.006, 0] for pt in pts]
        tube(b, pts, [0.011, 0.010, 0.0087, 0.0065], color, "hide", res=6, axis=R[:, 0])
        ball(b, pts[-1], 0.0071, A(color) * 1.02, res=5)
        if style in ("touch", "wave"):
            direction = R @ rot(np.degrees(ang))
            ball(
                b,
                pts[-1] - direction @ [0, 0.0054, 0.0065],
                [0.0046, 0.0068, 0.0017],
                A(color) * [1.047, 1.091, 1.152],
                R=direction,
                res=6,
            )
        if i == 0 and style == "pinch":
            ball(
                b,
                pts[-1] + R @ [0, 0.003, -0.006],
                [0.0049, 0.0078, 0.0022],
                A(color) * [1.032, 1.15, 1.21],
                res=8,
                R=R @ rot(48),
            )
    if style == "pinch":
        path = [[-0.023, 0.028, 0], [-0.042, 0.058, 0.031], [-0.043, 0.091, 0.044], [-0.035, 0.123, 0.036]]
    elif style == "touch":
        path = [[-0.022, 0.023, 0.002], [-0.042, 0.044, 0.01], [-0.047, 0.077, 0.019], [-0.035, 0.091, 0.026]]
    elif style == "wave":
        path = [[-0.022, 0.016, 0], [-0.049, 0.042, 0.009], [-0.069, 0.078, 0.007]]
    else:
        path = [[-0.026, 0.023, 0.004], [-0.04, 0.05, 0.027], [-0.018, 0.071, 0.042]]
    pts = tr(A(path) * [side, 1, 1])
    tube(b, pts, np.linspace(0.018, 0.009, len(pts)), color, "hide", res=6)
    ball(b, pts[-1], 0.009, color, res=5)
    return tr([-0.034 * side, 0.126, 0.033])


def arm(b, w, A0, E, W, R, style, side, jacket=False):
    clr = skin[w]
    fab = navy if jacket else A(fabric[w])
    V = E - A0
    L = W - E
    if jacket:
        tube(
            b,
            [A0 - V * 0.16, A0, A0 + 0.38 * V, A0 + 0.82 * V, E, E + 0.12 * L, E + 0.29 * L, W - 0.12 * L, W],
            [0.04, 0.079, 0.073, 0.056, 0.064, 0.055, 0.057, 0.041, 0.042],
            fab,
            "tee",
            res=13,
        )
    else:
        tube(
            b,
            [A0 + V * 0.29, A0 + V * 0.65, E, E + 0.29 * L, W - 0.08 * L, W, W + 0.082 * L],
            [0.053, 0.048, 0.039, 0.044, 0.029, 0.027, 0.022],
            clr,
            "hide",
            res=11,
        )
        tube(
            b,
            [A0 - 0.17 * V, A0, A0 + 0.22 * V, A0 + 0.52 * V, A0 + 0.57 * V, A0 + 0.58 * V],
            [0.034, 0.072, 0.073, 0.064, 0.065, 0.045],
            fab,
            "tee",
            res=14,
        )
        tube(b, [A0 + 0.513 * V, A0 + 0.529 * V], 0.065, fab * 0.77, "twill", res=14)
    if w == "D":
        for d in [0.12, 0.158]:
            tube(b, [W - d * L, W - (d + 0.018) * L], 0.032, [0.984, 0.68, 0.234], m=7, res=12)
    if jacket:
        for t0 in [0.11, 0.16, 0.21]:
            ball(b, W - L * t0 + unit(np.cross(L, [0, 0, 1])) * (0.042 * side), 0.0055, gold, m=7, res=6)
    if jacket:
        tube(
            b,
            [W - 0.014 * unit(L), W + 0.004 * unit(L), W + 0.006 * unit(L)],
            [0.043, 0.042, 0.025],
            fab,
            "twill",
            res=14,
            axis=R[:, 0],
        )
    if style == "custom":
        return W
    return hand(b, W, R, clr, style, side)


def torso(b, actor, H, R, jacket=False):
    w = actor.w
    d = w == "D"
    clr = skin[w]
    fab = A(fabric[w])

    def tr(p):
        return A(p) @ R.T + H

    def surf(rows, a=np.linspace(-pi, pi, 29)):
        return tr([np.stack([rx * np.sin(a), a * 0 + y, rz * np.cos(a) + z], 1) for y, rx, rz, z in rows])

    def piece(q, c, t, uv=None):
        b.grid(q, c, t, flip=True, uv=uv)

    neck = [
        (0.022, 0.044, 0.052, -0.026),
        (-0.064, 0.052, 0.056, -0.028),
        (-0.10, 0.07, 0.074, -0.023),
        (-0.135, 0.104, 0.09, -0.019),
        (-0.185, 0.138, 0.102, -0.01),
    ]
    piece(surf(neck), A(clr) * 0.765, "hide")
    rows = [
        (-0.106, 0.072, 0.074, -0.022),
        (-0.108, 0.12, 0.092, -0.021),
        (-0.127, 0.181, 0.101, -0.022),
        (-0.17, 0.216, 0.121, -0.023),
        (-0.238, 0.204, 0.139, -0.02),
        (-0.3, 0.186, 0.14, -0.018),
        (-0.381, 0.166, 0.124, -0.014),
        (-0.46, 0.152, 0.123, -0.024),
        (-0.515, 0.17, 0.132, -0.024),
        (-0.539, 0.176, 0.138, -0.022),
        (-0.557, 0.166, 0.124, -0.022),
    ]
    if d:
        rows = [(y, rx * 0.9, rz * 1.03, z) for y, rx, rz, z in rows]
    piece(surf(rows), fab, "tee")
    if d:
        a = np.linspace(-1.05, 1.05, 25)
        yy = -0.108 - 0.09 * np.cos(a) ** 3
        xx = 0.117 * np.sin(a)
        rx, rz, cz = [np.interp(-yy, -A(rows)[:, 0], A(rows)[:, k]) for k in (1, 2, 3)]
        ch = tr(np.stack((xx, yy, cz + 0.005 + rz * np.sqrt(1 - (xx / rx) ** 2)), 1))
        tube(b, ch, 0.0019, gold, m=7, res=5)
        ball(b, tr([0, -0.207, 0.12]), [0.008, 0.012, 0.005], gold, m=7, res=8, R=R)
    collar = [
        (-0.091, 0.065, 0.067, -0.025),
        (-0.091, 0.074, 0.076, -0.024),
        (-0.102, 0.089, 0.083, -0.022),
        (-0.105, 0.092, 0.084, -0.022),
    ]
    piece(surf(collar), fab * 0.74, "twill")
    if not d:
        piece(
            surf(
                [(y, rx + 0.002, rz + 0.002, z) for y, rx, rz, z in rows[3:7]],
                np.linspace(-0.46, 0.46, 17) if jacket else np.linspace(-0.724, 0.724, 17),
            ),
            [1, 1, 1],
            w + "print",
        )
    if jacket:
        for sign in [-1, 1]:
            angles = np.linspace(0.0, pi, 17)[None, :]
            edges = A([0.51, 0.46, 0.455, 0.56, 0.55, 0.53, 0.425, 0.065, 0.01, 0.01, 0.01])[:, None]
            a = sign * (angles * (1 - edges / pi) + edges)
            q = tr(
                [
                    np.stack(
                        [(rx + 0.014) * np.sin(aa), aa * 0 + y + 0.006, (rz + 0.015) * np.cos(aa) + z], 1
                    )
                    for aa, (y, rx, rz, z) in zip(a, rows)
                ]
            )
            b.grid(q, navy, "twill", flip=sign == 1)
            l = q[:9, 0]
            o = q[:9, 2]
            l = l + R[:, 2] * 0.004
            o = o + R[:, 2] * 0.012
            o[3] = 0.66 * l[3] + 0.34 * o[3]
            o[6:] = l[6:] * 0.83 + o[6:] * 0.17
            b.grid(np.stack((l, o), 1), lapel, "twill", flip=sign == 1)
            tube(b, l, 0.0023, [0.23, 0.29, 0.39], res=5)
        for y in [-0.415, -0.492]:
            ball(b, tr([0, y, 0.127]), 0.009, gold, m=7, res=8)
        box(b, tr([0.12, -0.259, 0.14]), [0.044, 0.009, 0.006], lapel, "twill", R=R @ rot(0, 25, 3))
        box(b, tr([0.119, -0.241, 0.139]), [0.03, 0.013, 0.003], [0.91, 0.81, 0.63], R=R @ rot(0, 32, 6))
    return tr


def seated(b, actor, hip, R):
    w = actor.w
    p, n, u, idx = actor.legs
    p = p.copy()
    p[:, 1] -= 0.035 * smooth((p[:, 1] - 0.145) / 0.095)
    b.add(p @ R.T + hip, n @ R.T, u, idx, [0.81, 0.82, 0.87], w + "6")
    boots = [(hip + R @ [d * 0.177, -0.328, 0.41], R @ rot(0, 7 * d)) for d in [-1, 1]]

    a = np.linspace(-pi, pi, 13)
    for pt, R in boots:
        layers = [
            (0.070, 0.046, 0.05, 0),
            (0.017, 0.052, 0.061, 0),
            (-0.023, 0.057, 0.112, 0.041),
            (-0.044, 0.06, 0.131, 0.059),
            (-0.077, 0.061, 0.132, 0.06),
            (-0.081, 0, 0, 0.06),
        ]
        q = (
            A([np.stack([rx * np.sin(a), a * 0 + y, rz * np.cos(a) + dz], 1) for y, rx, rz, dz in layers])
            @ R.T
            + pt
        )
        b.grid(q[:4], [0.222, 0.155, 0.128], "hide", flip=True)
        b.grid(q[3:], [0.098, 0.093, 0.096], "twill", flip=True)
