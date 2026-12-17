"""Bent ivy and pelargonium cutouts. Each spray has a branching stem."""

from craft import *


def leaf(m, p, R, size, color, name, mode):
    # The central vein folds inwards.
    q = A(
        [
            [[-0.38, 0.5, 0], [0, 0.5, 0.01], [0.38, 0.5, 0]],
            [[-0.5, 0.01, 0.18], [0, 0, 0.07], [0.5, 0.01, 0.18]],
            [[-0.36, -0.46, -0.04], [0, -0.5, 0.02], [0.36, -0.46, -0.04]],
        ]
    )
    m.grid(q @ R.T * size + p, color, name, mode, flip=True)


def cascade(m, rng, p, q, size, count, color, mode=27):
    t = np.linspace(0, 1, count)
    branch = mix(p, q, t[:, None]) + np.sin(t[:, None] * pi * rng.uniform(1, 3)) * [0.016, 0.004, 0.015]
    m.rod(branch, np.linspace(0.004, 0.001, count), "453622", "pitted", N=5)
    for j, pos in enumerate(branch):
        s = (-1) ** j
        r = rot(rng.uniform(-33, 42), rng.uniform(-46, 46), s * rng.uniform(15, 77))
        w = size * rng.uniform(0.62, 1.26) * (1 - 0.45 * t[j] ** 2)
        cl = shade(color, rng.uniform(0.56, 1.21))
        leaf(m, pos + r @ [0, -0.41 * w, 0.005], r, w, cl, "ivy", mode)


def vine(m):
    rng = np.random.default_rng(317)
    for i in range(17):
        x = rng.uniform(-0.53, 0.5)
        end = 0.997 - rng.uniform(0.024, 0.133) - 0.11 * abs(x) + 0.115 * soft((x + 0.06) / 0.21)
        cascade(
            m,
            rng,
            [x, 1.12, -0.47],
            [x + rng.uniform(-0.122, 0.083), end, -0.424 + rng.uniform(-0.025, 0.044)],
            0.085,
            10,
            [0.78, 0.72, 0.66],
        )
    for i in range(4):
        x = rng.uniform(-0.49, -0.45)
        cascade(
            m,
            rng,
            [x, 1.079, -0.41],
            [x + rng.uniform(-0.059, 0.04), 0.414 + rng.uniform(-0.26, 0.16), -0.348],
            0.073,
            18,
            [0.91, 0.86, 0.63],
        )
    for i in range(3):
        x = rng.uniform(-0.28, -0.17)
        cascade(
            m,
            rng,
            [x, 1, -0.466],
            [x + 0.036, 0.717 + rng.uniform(-0.05, 0.13), -0.465],
            0.068,
            9,
            [1.05, 0.98, 0.76],
        )
    for i in range(3):
        x = rng.uniform(0.4, 0.494)
        cascade(
            m,
            rng,
            [x, 0.978, -0.354],
            [x - 0.04, 0.864 + rng.uniform(-0.07, 0.11), -0.346],
            0.066,
            14,
            [0.89, 0.84, 1],
        )


def florets(m, rng, P, r, c, count=15, mode=2):
    m.ball(P, r * 0.69, shade(c, 0.62) * rgb("ae2a42"), "fur", mode, 8)
    for j in range(count):
        a = j * 2.4
        k = j / (count - 1)
        n = unit([cos(a) * np.sqrt(1 - k * k), sin(a) * np.sqrt(1 - k * k), k])
        w = r * rng.uniform(0.69, 1.17)
        ang = rot(-n[1] * 49, n[0] * 49, rng.uniform(-110, 120))
        cl = shade(c, rng.uniform(0.83, 1.22) * (0.8 + 0.25 * k))
        m.panel(P + r * 0.75 * n, w, w, cl, "petals", mode, ang)


def planter(m):
    rng = np.random.default_rng(1259)
    p = A([-0.289, -0.221, 0.282])
    with m.at(p):
        m.lathe(
            O,
            [
                (-0.237, 0.087),
                (-0.221, 0.097),
                (-0.199, 0.093),
                (-0.056, 0.127),
                (-0.05, 0.14),
                (-0.012, 0.142),
                (-0.008, 0.13),
                (-0.012, 0.104),
                (-0.035, 0.101),
                (-0.036, 0.001),
            ],
            [0.78, 0.77, 0.73],
            "terra",
            0,
            14,
            tile=[2, 1],
        )
        for h, r in [(-0.054, 0.137), (-0.003, 0.144)]:
            m.lathe(
                O,
                [(h - 0.006, r - 0.003), (h - 0.003, r), (h + 0.003, r), (h + 0.006, r - 0.006)],
                [0.89, 0.86, 0.78],
                "terra",
                0,
                14,
                tile=[2, 0.15],
            )
        m.lathe(O, [(-0.099, 0.118), (-0.08, 0.124)], [0.76, 0.68, 0.59], "salt", 0, 14, tile=[3, 0.2])
        m.ball([0, -0.034, 0], [0.124, 0.021, 0.122], "301e1e", "grain")
        for i in range(74):
            a = i * 2.41
            h = rng.uniform(0.015, 0.131)
            w = 0.16 - 0.73 * h
            P = A([w * cos(a), h, w * sin(a)])
            R = rot(*rng.uniform([-50, -65, -162], [61, 64, 162]))
            col = shade([0.97, 0.99, 0.87], rng.uniform(0.49, 0.89) + h * 2)
            m.rod([[0, -0.02, 0], P], 0.0017, "535626", N=4)
            leaf(m, P, R, rng.uniform(0.064, 0.105), col, "roseleaf", 2)
        for i in range(6):
            a = i * 1.09
            P = A([0.117 * cos(a), 0.006, 0.097 * sin(a)])
            cascade(
                m,
                rng,
                P,
                P * [1.21, 0, 1] + [0.027, -rng.uniform(0.101, 0.219), 0.055],
                0.052,
                11,
                [1, 1, 0.81],
                2,
            )
        for i, (x, y, z, r) in enumerate(
            [
                (-0.11, 0.21, 0, 0.042),
                (-0.043, 0.178, 0.085, 0.052),
                (0.025, 0.129, 0.112, 0.04),
                (0.067, 0.177, 0.035, 0.045),
                (0.119, 0.094, 0.053, 0.043),
                (0.01, 0.223, -0.02, 0.041),
                (0.08, 0.123, -0.048, 0.033),
            ]
        ):
            P = A([x, y, z])
            m.rod([[0, -0.021, 0], P * [0.43, 0.7, 0.64], P], 0.0021, "58682d", N=5)
            florets(m, rng, P, r, ([0.87, 0.82, 0.78] if i % 3 else [0.92, 1.14, 1.03]), 13)
