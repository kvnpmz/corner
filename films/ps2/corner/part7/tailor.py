from wardrobe import *

cloth = {"M": A([0.184, 0.302, 0.345]), "G": A([0.358, 0.229, 0.253])}
shirt = A([1.04, 1.015, 0.944])
silk = A([0.124, 0.091, 0.145])


def bolts():
    rng = np.random.default_rng(600)
    y, x = np.mgrid[:512, :512]
    for k in ("check", "stripe", "silk"):
        q = 0.865 + 0.04 * np.cos(0.98 * x + 1.8 * y) + 0.03 * rng.normal(size=x.shape)
        if k == "check":
            q += 0.087 * ((y % 48) < 4) + 0.09 * ((x % 32) < 3) - 0.064 * ((x % 32) < 9)
        elif k == "stripe":
            q += 0.113 * ((x % 19) < 2)
        else:
            q += 0.11 * np.cos(0.15 * (x + y))
        register(k, Image.fromarray(np.uint8(255 * np.clip(q, 0, 1))))
    im = Image.new("RGB", (512, 1536), "#20192b")
    d = ImageDraw.Draw(im)
    for i, word in enumerate(("NO", "PLANS", "TODAY")):
        tile = Image.new("RGB", (600, 200), "#20192b")
        f = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf", 128)
        ImageDraw.Draw(tile).text(
            (300, 100), word, "#fff3cc", font=f, anchor="mm", stroke_width=3, stroke_fill="#fff3cc"
        )
        a = tile.crop(Image.fromarray(np.uint8(A(tile)[:, :, 0] > 80)).getbbox()).resize(
            (266 if i == 0 else 460, 127)
        )
        im.paste(a, ((512 - a.width) // 2, 583 + i * 163))
    for y in [527, 544, 1074, 1091]:
        d.line((36, y, 476, y), fill="#d6aa73", width=6)
    register("letters", im)


bolts()


def suit(b, w, H, R, sw=0):
    def tr(p):
        return A(p) @ R.T + H

    wool = cloth[w]
    pattern = "stripe" if w == "M" else "check"
    a = np.linspace(-pi, pi, 15)

    def make(rows, c, t):
        q = tr([np.stack([rx * np.sin(a), a * 0 - y, rz * np.cos(a) + z], 1) for y, rx, rz, z in rows])
        b.grid(q, c, t, flip=True)

    make(
        [(-0.036, 0.047, 0.052, -0.025), (0.066, 0.057, 0.065, -0.024), (0.117, 0.076, 0.074, -0.022)],
        A(skin[w]) * 0.81,
        "hide",
    )
    make(
        [(0.059, 0.055, 0.064, -0.024), (0.061, 0.066, 0.071, -0.024), (0.118, 0.096, 0.096, -0.021)],
        shirt,
        "twill",
    )
    # Chest cross sections and lapel roll
    rows = A(
        [
            [0.091, 0.079, 0.089, -0.022, 0.066],
            [0.11, 0.142, 0.104, -0.022, 0.082],
            [0.129, 0.205, 0.112, -0.022, 0.103],
            [0.159, 0.22, 0.125, -0.021, 0.108],
            [0.176, 0.222, 0.131, -0.02, 0.112],
            [0.196, 0.219, 0.137, -0.02, 0.104],
            [0.24, 0.209, 0.151, -0.021, 0.099],
            [0.3, 0.194, 0.15, -0.018, 0.087],
            [0.357, 0.176, 0.141, -0.02, 0.071],
            [0.404, 0.168, 0.135, -0.022, 0.05],
            [0.445, 0.167, 0.136, -0.022, 0.009],
            [0.478, 0.17, 0.132, -0.022, 0],
            [0.536, 0.183, 0.14, -0.025, 0],
            [0.617, 0.182, 0.139, -0.029, 0],
            [0.66, 0.18, 0.132, -0.021, 0.045],
            [0.666, 0.178, 0.133, -0.023, 0.064],
        ]
    )
    make(
        [(y, rx * 0.95, rz - 0.013, z) for y, rx, rz, z, edge in rows[[0, 2, 4, 6, 7, 9, 10, 12]]],
        shirt,
        "tee",
    )

    def depth(x, y):
        rx, rz, z = [np.interp(y, rows[:, 0], col) for col in rows.T[1:4]]
        return z + rz * np.sqrt(np.maximum(0.01, 1 - (x / rx) ** 2))

    for s in [-1, 1]:
        grid = []
        for y, rx, rz, z, edge in rows:
            a0 = np.linspace(np.arcsin(edge / rx), pi, 13)
            grid.append(np.stack([s * rx * np.sin(a0), a0 * 0 - y, z + rz * np.cos(a0)], 1))
        Q = A(grid)
        b.grid(tr(Q), wool, pattern, flip=s == 1)
        # rolling notch and silk facing
        l = Q[:11, 0].copy()
        l[:, 2] += 0.006
        x = np.minimum(
            rows[:11, 1] * 0.86, [0.068, 0.119, 0.151, 0.132, 0.118, 0.162, 0.148, 0.12, 0.094, 0.066, 0.012]
        )
        o = np.stack([x * s, l[:, 1], depth(x, -l[:, 1]) + 0.008], 1)
        q = np.stack([l, 0.68 * l + 0.32 * o + [0, 0, 0.006], o], 1)
        b.grid(tr(q), wool * 1.29, "silk", flip=s == 1)
        tube(b, tr(l), 0.0019, wool * 0.65, res=3)
        tube(b, tr(o), 0.0014, wool * 1.5, res=3)

        def patch(xy, c, z=0.013):
            q = tr([[s * x, -y, depth(x, y) + z] for x, y in xy])
            b.add(
                q,
                np.tile(R[:, 2], (len(q), 1)),
                A(xy) * 9,
                [[0, i, i + 1] for i in range(1, len(q) - 1)],
                c,
                "twill",
            )

        patch([(0.009, 0.095), (0.057, 0.074), (0.085, 0.119), (0.064, 0.191)], shirt, 0.014)
        # Welt and flap follow the curved waist, including the rolled outer edge.
        u = np.linspace(0, 1, 7)[None, :]
        v = A([0, 0.15, 0.9, 1])[:, None]
        px = 0.044 + 0.108 * u + 0.002 * np.cos(u * pi) * v**5
        py = 0.481 - 0.012 * u + 0.035 * v
        pz = depth(px, py) + 0.004 + 0.003 * v
        flap = tr(np.stack([s * px, -py, pz], 2))
        b.grid(flap, wool * 1.129, "twill", flip=s == 1)
        tube(b, flap[-1], 0.0018, wool * 0.64, res=3, axis=[0, 1, 0])
        tube(b, flap[1], 0.002, wool * 1.29, res=3, axis=[0, 1, 0])
        if s > 0:
            patch(
                [(0.093, 0.266), (0.115, 0.236), (0.134, 0.253), (0.15, 0.24), (0.156, 0.267)],
                A([0.98, 0.757, 0.419]),
                0.031,
            )
            patch([(0.09, 0.262), (0.166, 0.253), (0.166, 0.268), (0.09, 0.278)], wool * 1.33, 0.034)
    for y in [0.449, 0.533]:
        ball(
            b, tr([0, -y, depth(0, y) + 0.005]), [0.010, 0.010, 0.005], [0.15, 0.106, 0.084], m=7, res=6, R=R
        )
    # Four-in-hand. V in the texture is measured down the shirt.
    y = A([0.108, 0.13, 0.153, 0.182, 0.206, 0.244, 0.29, 0.33, 0.36, 0.39, 0.405, 0.436])
    u = np.linspace(-1, 1, 5)[None, :]
    X = A([0.016, 0.023, 0.033, 0.041, 0.047, 0.058, 0.061, 0.063, 0.064, 0.064, 0.064, 0.064])[:, None] * u
    Y = y[:, None] + 0 * u
    Y[-1] -= 0.031 * abs(u[0])
    Z = depth(0, Y) + 0.009 + 0.004 * (1 - u**2)
    X += sw * (Y - 0.106)
    b.grid(
        tr(np.stack((X, -Y, Z), 2)),
        [1.19] * 3,
        "letters",
        flip=True,
        uv=np.stack([0.50 + 0.50 * u + 0 * Y, (Y - 0.108) / 0.328], 2),
    )
    make(
        [
            (0.085, 0.024, 0.012, 0.074),
            (0.098, 0.033, 0.023, 0.089),
            (0.126, 0.021, 0.019, 0.108),
            (0.133, 0.016, 0.012, 0.111),
        ],
        silk * 1.47,
        "silk",
    )
    return tr


def sleeve(b, w, S, E, W, R, side, style="loose"):
    wool = cloth[w]
    V, L = E - S, W - E
    tube(
        b,
        [
            S - 0.17 * V,
            S - 0.11 * V,
            S,
            S + 0.35 * V,
            S + 0.78 * V,
            E - 0.08 * V,
            E,
            E + 0.11 * L,
            E + 0.24 * L,
            E + 0.29 * L,
            W - 0.13 * L,
            W - 0.05 * L,
            W - 0.049 * L,
        ],
        [0.032, 0.063, 0.077, 0.069, 0.057, 0.054, 0.062, 0.05, 0.055, 0.052, 0.043, 0.044, 0.029],
        wool,
        "stripe" if w == "M" else "check",
        res=9,
        axis=[0, 0, 1] if abs(unit(L)[2]) < 0.86 else [1, 0, 0],
    )
    tube(b, [W - 0.07 * L, W, W + 0.005 * L], [0.035, 0.036, 0.024], shirt, "twill", res=8)
    for u in [0.13, 0.19, 0.25]:
        ball(b, W - L * u + unit(np.cross(L, [1, 0, 0])) * 0.044, 0.004, gold, m=7, res=5)
    hand(b, W, R, skin[w], style, side)


def legs(b, w, H, formal, turn=0):
    c = cloth[w] if formal else A([0.265, 0.289, 0.355])
    t = ("stripe" if w == "M" else "check") if formal else "twill"
    a = np.linspace(-pi, pi, 11)
    if not formal:

        def waist(rings, col):
            q = (
                A([np.stack((rx * np.sin(a), a * 0 - y, rz * np.cos(a)), 1) for y, rx, rz in rings])
                + H
                + [0, 0, -0.021]
            )
            b.grid(q, col, "twill", flip=True)

        waist(
            [
                (0.552, 0.156, 0.097),
                (0.597, 0.176, 0.126),
                (0.642, 0.18, 0.12),
                (0.702, 0.149, 0.087),
                (0.73, 0.067, 0.024),
            ],
            c,
        )
        waist(
            [(0.543, 0.17, 0.132), (0.55, 0.177, 0.135), (0.595, 0.18, 0.133), (0.601, 0.173, 0.12)],
            [0.155, 0.117, 0.109],
        )
        box(b, H + [0, -0.579, 0.114], [0.034, 0.019, 0.006], [0.654, 0.507, 0.33], m=7)
        box(b, H + [0, -0.579, 0.121], [0.024, 0.012, 0.002], [0.179, 0.127, 0.114])
        for sx in [-1, 1]:
            box(b, H + [sx * 0.074, -0.576, 0.102], [0.011, 0.028, 0.008], c, "twill", R=rot(0, sx * 27))
    for s in [-1, 1]:
        F = A([round(H[0], 1) + s * 0.123, 0, 0])
        F[0] = (-0.285 if w == "M" else 0.285) + s * 0.122
        R = rot(0, s * 10 + turn)
        a = np.linspace(-pi, pi, 11)
        layers = []
        for y, rx, rz, dz in [
            [0.12, 0.039, 0.05, 0],
            [0.067, 0.052, 0.073, 0.006],
            [0.049, 0.057, 0.124, 0.049],
            [0.024, 0.058, 0.133, 0.053],
            [0.021, 0.061, 0.134, 0.053],
            [0, 0.061, 0.134, 0.053],
        ]:
            layers.append(np.stack([rx * np.sin(a), a * 0 + y, rz * np.cos(a) + dz], 1))
        q = A(layers) @ R.T + F
        b.grid(q[:4], [0.219, 0.114, 0.081], "hide", 21, flip=True)
        b.grid(q[3:], [0.094, 0.071, 0.076], "hide", flip=True)
        hip = H + [s * 0.081, -0.608, -0.026]
        q = []
        for u, r in [
            (0, 0.089),
            (0.081, 0.097),
            (0.16, 0.093),
            (0.33, 0.084),
            (0.404, 0.077),
            (0.451, 0.073),
            (0.471, 0.079),
            (0.49, 0.074),
            (0.53, 0.071),
            (0.56, 0.075),
            (0.64, 0.074),
            (0.817, 0.063),
            (0.866, 0.067),
            (0.90, 0.064),
            (0.926, 0.071),
            (0.935, 0.069),
        ]:
            crease = 0.013 * bell(a / 0.181)
            dr = r + 0.004 * sin(u * 49 + s) * np.cos(a * 3 + u * 17)
            wave = 0.016 * np.sin(a + s * 1.4 + u * 18) if 0.398 < u < 0.64 or 0.84 < u < 0.936 else 0
            q.append(
                np.stack([dr * np.sin(a), a * 0 + wave, (1.18 * dr + crease) * np.cos(a)], 1)
                + hip * (1 - u)
                + F * u
                + [0, 0.009, 0.029 * sin(u * pi)]
            )
        q = A(q)[[0, 1, 3, 5, 6, 8, 9, 11, 12, 13, 14, 15]]
        b.grid(q, c, t, flip=True)
        tube(b, q[1:, -3 if s == 1 else 3], 0.00186, c * 0.79, res=3, axis=[0, 0, 1])
        tube(b, q[-2], 0.0017, c * 0.87, res=3, axis=[0, 1, 0])
        ball(b, F + [0, 0.004, 0.034], [0.127, 0.005, 0.213], [0.215, 0.138, 0.105], "hide", res=6)
