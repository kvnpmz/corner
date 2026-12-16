"""Stern of the Stella. The deck is the reference frame for the performance."""

import os

from model import A, O, X, Y, Z, col, cos, ease, mix, np, pi, ry, rz, sin


def camera(t):
    if os.getenv("CLOSE"):
        return (
            A([-0.014 - 0.058 * ease(t / 5.95), 0.476 - 0.039 * t / 6, 1.465]),
            A([-0.014, 0.382, -0.056]),
            30.5,
        )
    u = 0.68 * t / 6 + 0.32 * ease(t / 6)
    return mix([-0.146, 0.425, 2.27], [0.018, 0.36, 1.75], u), A([0.028, 0.245, 0.025]), 38.4


def make(m):
    rail(m)
    buoy(m)
    wheelhouse(m)


def rail(m):
    # Layered cross section of the teak cap and its brass edge.
    m.box([0, -0.033, 0.05], [2, 0.066, 0.258], "894729", "elm", scale=1.45)
    m.box([0, -0.058, 0.052], [2, 0.012, 0.263], "432119", "elm", scale=1.19)
    m.box([0, -0.066, 0.053], [2, 0.008, 0.241], "b77b36", "metal", scale=1.75)
    m.box([0, -0.088, 0.054], [2, 0.036, 0.23], "462d23", "elm", scale=1.35)
    m.box([0, -0.32, 0.02], [2, 0.515, 0.241], "214650", "elm", scale=0.98)
    # continuous sign with reveals in the siding
    for k in range(5):
        y = 0.940 - k * 0.202
        x = -0.489
        z = 0.146 - 0.001 * (k % 2)
        p = [[x, -0.49 + 0.411 * v, z] for v in [y - 0.198, y]]
        m.quad(
            [p[0], p[0] + X * 0.833, p[1] + X * 0.833, p[1]],
            "ffffff",
            "stella",
            (0.999, 0.198),
            (0, y - 0.198),
        )
        m.box([-0.07, p[0][1] - 0.002, 0.144], [0.84, 0.004, 0.0035], "111e25")
    for x in [-0.405, 0.254]:
        m.box([x, -0.37, 0.152], [0.038, 0.56, 0.022], "183234", "metal", scale=1.9)
        for h in range(5):
            m.ball([x, -0.136 - 0.081 * h, 0.161], [0.007, 0.007, 0.005], "81523a", "metal", 8)
    for x in [-0.448, 0.295]:
        m.box([x, -0.035, 0.05], [0.041, 0.077, 0.268], "573728", "metal", scale=2)
        for h in [-0.019, -0.05]:
            m.ball([x, h, 0.184], 0.005, "c79b5c", "metal", 8)


def buoy(m):
    # Four canvas straps, a braided safety line, suspended on the starboard side.
    ctr = A([0.413, -0.343, 0.235])

    def arc(a):
        return A([sin(a), cos(a), 0])

    def loop(a, b, n, r, w, c, tex):
        pts = []
        shades = []
        for th in np.linspace(a, b, n):
            row = []
            for u in np.arange(10) * pi / 5:
                row.append(ctr + arc(th) * (r + w * cos(u)) + Z * w * sin(u))
                shades.append(
                    col(c) * (0.812 + 0.18 * sin(u) + 0.14 * cos(u) * cos(th) - 0.19 * max(0, -cos(u)))
                )
            pts.append(row)
        m.rings(A(pts), A(shades), tex, 0.22, tile=(0.56, 2 if n > 20 else 0.23))

    loop(0, 2 * pi, 37, 0.211, 0.065, "dc5124", "metal")
    for j in range(4):
        a = j * pi / 2 + 0.29
        loop(a - 0.162, a + 0.162, 5, 0.211, 0.068, "e4ce9b", "cloth")
        for b in [a - 0.148, a + 0.143]:
            loop(b - 0.009, b + 0.009, 2, 0.211, 0.069, "a08363", "cloth")
        pts = [
            ctr
            + arc(a + q * pi * 0.5) * (0.268 + 0.074 * sin(pi * q))
            - 0.053 * Y * sin(pi * q)
            + Z * 0.046
            for q in np.linspace(0, 1, 11)
        ]
        m.tube(pts, 0.009, "b09260", "rope", 7, 0.38, tile=(1, 4.5))
        with m.at(pts[0], rz(-a)):
            m.box(O, [0.041, 0.029, 0.028], "b39f71", "cloth", scale=4)
    # leather back straps over the rail
    for x in [0.307, 0.495]:
        m.box([x, -0.102, 0.194], [0.039, 0.214, 0.014], "59311d", "elm", scale=2)
        m.box([x, 0.005, 0.09], [0.039, 0.01, 0.222], "65422b", "metal")
        m.ball([x, -0.033, 0.203], 0.0073, "b4874d", "metal", 7)


def wheelhouse(m):
    # Receding planks and corner post
    with m.at([-0.407, 0, -0.70], ry(25)):
        for i in range(12):
            y = -0.29 + i * 0.145
            m.box(
                [-0.62, y, -0.05],
                [1.22, 0.14, 0.12],
                "d3ac78",
                "elm",
                scale=1.2,
                ofs=(0.15 * i, 0.13 * i),
            )
        m.box(O + [0, 0.53, 0], [0.088, 2, 0.119], "41281e", "elm", scale=1.22)
        m.box([0.029, 0.53, 0.051], [0.021, 2, 0.023], "956438", "elm", scale=1.1)
        m.box([-0.28, 1.145, 0.064], [1.31, 0.12, 0.44], "4c2c21", "elm", scale=1.58)
        m.box([-0.28, 1.091, 0.079], [1.32, 0.021, 0.454], "785038", "elm", scale=1.18)
        m.box([-0.227, 0.544, 0.013], [0.29, 0.656, 0.018], "573123", "elm")
        m.box([-0.225, 0.55, 0.026], [0.25, 0.611, 0.01], "d07a38", "metal")
        for y in [0.353, 0.596, 0.801]:
            m.box([-0.23, y, 0.043], [0.278, 0.016, 0.022], "5b3824", "elm")
        for y in [0.214, 0.948]:
            m.box([0, y, 0.003], [0.1, 0.066, 0.135], "3f3532", "metal", scale=3)
            m.ball([0, y, 0.073], 0.011, "977240", "metal", 8)
    with m.at([-0.305, 0.721, -0.457]):
        m.tube([[0, 0.163, 0], [0, 0.376, 0]], 0.009, "34221a", "metal")
        lamp(m)
    # dark standing rigging
    m.tube([[-0.288, 0.182, -0.85], [-0.113, 1.65, -1.25]], 0.009, "453128", "rope", 8, tile=(1, 9))


def lamp(m):
    brass = "563421"
    dark = "321e18"

    def brasswork(profile, c):
        m.lathe(O, profile, c, "metal", 10, 0.21)

    brasswork(
        [
            (-0.157, 0.001),
            (-0.151, 0.04),
            (-0.129, 0.066),
            (-0.118, 0.082),
            (-0.092, 0.083),
            (-0.087, 0.066),
            (-0.087, 0.002),
        ],
        brass,
    )
    brasswork([(-0.128, 0.084), (-0.121, 0.086), (-0.115, 0.083)], dark)
    brasswork(
        [
            (0.091, 0.001),
            (0.092, 0.092),
            (0.101, 0.092),
            (0.132, 0.047),
            (0.158, 0.042),
            (0.166, 0.02),
            (0.17, 0.001),
        ],
        brass,
    )
    brasswork([(0.096, 0.092), (0.102, 0.094), (0.105, 0.084)], dark)
    m.lathe(
        O,
        [(-0.096, 0.063), (-0.053, 0.069), (0.065, 0.066), (0.098, 0.058)],
        [1.46, 1.26, 1.15],
        "lamp",
        10,
        0.56,
        -1,
        tile=(3, 1),
    )
    for j in range(6):
        p = ry(60 * j + 30) @ Z
        m.tube(
            [
                k * p + h * Y
                for k, h in [(0.068, -0.114), (0.077, -0.079), (0.077, 0.053), (0.063, 0.105)]
            ],
            0.0048,
            dark,
            "metal",
            6,
        )
    for y in [-0.046, 0.041]:
        m.tube([ry(j * 30) @ Z * 0.076 + Y * y for j in range(13)], 0.0035, brass, "metal", 6, ref=Y)


def move(m, t):
    for j in range(2):
        u = t - 0.69 * j
        phase = u * (8.1 + j * 0.7) + 0.6
        z = -24.0 - j * 6 - 1.4 * u
        x = 9.0 - 3.08 * u + 0.36 * j
        y = 4.08 + 0.72 * sin(0.79 * u) + 1.95 * j - 0.12 * cos(phase)
        beat = sin(phase) * (0.91 - 0.84 * ease((u - 1.55) / 0.81) + 0.62 * ease((u - 3.2) / 0.43))
        with m.at([x, y, z], ry(36 - 8 * u) @ rz(13 * sin(1.97 * u) + 5)):
            gull(m, beat, j)
    with m.at([0, 0.132 * sin(t * 1.85), -44], rz(1.35 * sin(t * 1.37 - 0.5))):
        m.quad([[-37, -14, 0], [16, -14, 0], [16, 20, 0], [-37, 20, 0]], "ffffff", "port", spec=-2)


def gull(m, beat, j):
    c = "473948" if j == 0 else "645362"
    m.tube(
        [[0, 0.034, -0.244], [0, 0, -0.1], [0, 0, 0.071], [0, 0.037, 0.179], [0, 0.04, 0.226]],
        [0.008, 0.056, 0.062, 0.036, 0.012],
        c,
        "grain",
        5,
        0.12,
        -1,
        ref=X,
    )
    for sign in (-1, 1):
        a = rz(sign * (22 + beat * 38))
        b = rz(sign * (-13 + beat * 57))
        elbow = a @ [sign * 0.317, 0, 0.055]
        tip = elbow + b @ [sign * 0.355, 0, -0.147]
        m.quad(
            [[0, 0, 0.086], elbow + 0.071 * Z, elbow - 0.074 * Z, [0, 0, -0.105]], c, "flat", spec=-1
        )
        m.quad(
            [elbow - 0.074 * Z, elbow + 0.071 * Z, tip, mix(tip, elbow, 0.31) - Z * 0.048],
            c,
            "flat",
            spec=-1,
        )
        m.quad(
            [elbow - 0.011 * Y, elbow + 0.025 * Y, tip, mix(elbow, tip, 0.62) - Y * 0.018],
            c,
            "flat",
            spec=-1,
        )
        m.quad([[0, 0, 0], elbow + 0.025 * Y, elbow - 0.012 * Y, [0, -0.033, 0]], c, "flat", spec=-1)
