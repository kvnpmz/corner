from fast import cross_fast
from model import A, O, Rng, X, Y, Z, col, data, np, pi, ry, rz, uvquad
from paint import Image, ImageDraw, ImageFont, aged, cv, resize


def enamel():
    # A screen printed pennant, faded corners.
    rng = Rng(18)
    im = Image.new("RGB", (360, 260), "#202b30")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, 355, 255), 13, fill="#b74b23", outline="#eac991", width=5)
    d.rectangle((12, 12, 348, 182), fill="#dbb266")
    d.ellipse((173, 54, 263, 144), fill="#e05c22")
    d.polygon(
        [
            (12, 134),
            (82, 78),
            (120, 112),
            (163, 59),
            (247, 145),
            (269, 103),
            (348, 161),
            (348, 182),
            (12, 182),
        ],
        fill="#4d6968",
    )
    d.polygon([(119, 113), (163, 59), (195, 92), (162, 80), (156, 98), (144, 93)], fill="#f0dab6")
    for i in range(42):
        x = rng.uniform(22, 338)
        y = rng.uniform(164, 181)
        w = rng.uniform(6, 15)
        d.polygon([(x - w, y), (x, y - 4 * w), (x + w, y)], fill="#163a3e")
    d.rectangle((12, 171, 348, 182), fill="#163a3e")

    def lettering(text, y, size, c):
        d.text(
            (180, y),
            text,
            font=ImageFont.truetype(str(data / "DejaVuSans-Bold.ttf"), size),
            anchor="mm",
            fill=c,
        )

    lettering("CEDAR PASS", 35, 41, "#273939")
    lettering("COFFEE", 211, 58, "#f1dcb2")
    for x in [20, 340]:
        for y in [20, 240]:
            d.ellipse((x - 4, y - 4, x + 4, y + 4), "#48301d")
    a = resize(np.float32(im) / 255, 96, 70, cv.INTER_AREA)
    return a * (1 + aged(96)[:70, :, None])


def lamp(m):
    bronze = "44332a"
    with m.at([0.097, 0.754, 0.368], ry(12) * 0.9):
        m.tube([[0, 0.16, 0], [0, 0.9, 0]], 0.007, bronze)
        m.lathe(
            O,
            [(0.137, 0.071), (0.146, 0.071), (0.16, 0.044), (0.161, 0.022), (0.19, 0.019), (0.194, 0)],
            bronze,
            "iron",
            12,
            0.15,
            0.39,
        )
        m.lathe(
            O,
            [(-0.008, 0.182), (-0.002, 0.188), (0.004, 0.186), (0.006, 0.175)],
            bronze,
            "iron",
            12,
            0.18,
            0.3,
        )
        for i in range(12):
            with m.at(O, ry(i * 30)):

                def pane(x, y):
                    r = 0.185 - y * 0.84
                    return [x * r * 0.259, y, r * 0.966]

                for j, (y0, y1, tint) in enumerate(
                    [
                        (0, 0.022, [1.26, 0.65, 0.21]),
                        (0.025, 0.105, [1.25, 0.74, 0.27]),
                        (0.108, 0.122, [0.9, 0.32, 0.085]),
                        (0.125, 0.14, [1.24, 0.72, 0.27]),
                    ]
                ):
                    m.quad(
                        [pane(-1, y0), pane(1, y0), pane(1, y1), pane(-1, y1)],
                        tint,
                        "stucco",
                        (0.4, 0.4),
                        (0.25 * i, 0.17 * j),
                        spec=-1,
                    )
                m.tube([pane(1, 0), pane(1, 0.141)], 0.0034, bronze, sides=5)
                for h in [0.024, 0.107, 0.124]:
                    m.tube([pane(-1, h), pane(1, h)], 0.0025, bronze, sides=5)
                for q in range(3):
                    w = 0.6 - 0.12 * q
                    y = 0.036 + q * 0.015
                    a, b, c = [
                        A(pane(xx, yy)) + Z * 0.002 for xx, yy in [(-w, y), (w, y), (0, y + 0.034)]
                    ]
                    m.quad([a, b, c, c], "394338", "grain", spec=-1)
        m.lathe([0, 0.012, 0], [(0, 0.17), (0, 0.001)], [1.36, 0.97, 0.4], "grain", 12, 0.05, -1)


def inside(m, art):
    art["enamel"] = enamel()
    m.box([-0.767, 0.6, -0.53], [2.26, 3.6, 0.09], "704932", "planks", 0.54, ofs=(0.09, 0.12))
    m.box([1.25, -0.25, -0.53], [2.12, 0.99, 0.09], "85644c", "planks", 0.54)
    m.box([1.25, 1.74, -0.53], [2.12, 1.0, 0.09], "815136", "planks", 0.55)
    wood = "63412e"
    for y in [0.195, 1.24]:
        m.box([1.37, y, -0.449], [2.15, 0.097, 0.14], wood, "walnut", (1, 2))
        m.box([1.37, y + 0.05, -0.42], [2.16, 0.026, 0.19], "896348", "walnut", 1.6, 0.12)
    for x in [0.353, 1.79]:
        m.box([x, 0.73, -0.466], [0.094, 1.1, 0.132], wood, "walnut", (5, 0.39))
        m.box([x, 0.733, -0.397], [0.06, 1.11, 0.018], "906044", "walnut", (5, 0.48))
    for x in [0.426, 1.02, 1.62]:
        m.box([x, 0.743, -0.52], [0.029, 0.99, 0.055], "78503a", "walnut", (8, 0.43))
        m.box([x, 0.743, -0.485], [0.012, 0.99, 0.018], "895837", "iron", 1)
    m.box([1.04, 0.77, -0.51], [1.53, 0.028, 0.062], "745039", "walnut", 1.4)
    m.box([1.04, 0.264, -0.51], [1.53, 0.036, 0.068], wood, "walnut", 1.4)
    m.box([1.04, 0.282, -0.52], [1.53, 0.007, 0.052], "ab9074", "walnut", 1.0)
    with m.at([0.052, 0.889, -0.466], rz(-3)):
        m.box(O, [0.308, 0.224, 0.028], "36241a", "walnut")
        m.quad(
            [[-0.152, -0.11, 0.015], [0.152, -0.11, 0.015], [0.152, 0.11, 0.015], [-0.152, 0.11, 0.015]],
            "ffffff",
            "enamel",
        )
    for x in [-0.319, 0.264]:
        m.box([x, 0.78, -0.479], [0.027, 1.6, 0.022], wood, "walnut", (3, 0.47))
    # The banquette
    m.box([0, 0.021, -0.267], [2.21, 0.62, 0.114], "461e21", "leather", 1.9)
    for i in range(17):
        x = (i - 8) * 0.128
        m.lathe(
            [x, 0, -0.222],
            [
                (-0.21, 0.064, 0.057),
                (0.214, 0.064, 0.055),
                (0.291, 0.064, 0.046),
                (0.317, 0.062, 0.034),
                (0.319, 0.012, 0.01),
            ],
            "722627",
            "leather",
            12,
            0.69,
            0.19,
            tile=(0.86, 1.35),
            power=0.64,
        )
    m.box([0, 0.321, -0.234], [2.2, 0.043, 0.145], "d2a678", "leather", 2, 0.16)
    m.box([0, 0.354, -0.237], [2.25, 0.031, 0.166], "633622", "walnut", 1.27, 0.15)
    m.box([0, 0.344, -0.153], [2.25, 0.009, 0.009], "c19256", "iron", 2, 0.23)
    m.box([0, -0.03, 0.68], [1.32, 0.06, 1.0], [0.58, 0.395, 0.271], "walnut", 0.96, 0.065)
    lamp(m)
    breakfast(m)


def breakfast(m):
    ivory = "f9edcc"
    green = "36544c"
    with m.at([-0.337, 0.001, 0.683], ry(-12)):
        m.lathe(
            O,
            [
                (0, 0.004),
                (0, 0.086),
                (0.012, 0.135),
                (0.021, 0.142),
                (0.023, 0.142),
                (0.025, 0.14),
                (0.021, 0.125),
                (0.012, 0.102),
                (0.01, 0.074),
                (0.01, 0.001),
            ],
            ivory,
            "grain",
            24,
            0.4,
            0.24,
        )
        for r1, r2, y, h in [(0.131, 0.136, 0.0237, 0.0016), (0.123, 0.126, 0.0211, 0.001)]:
            m.lathe(O, [(y, r1), (y + h, r2)], green, "grain", 24, 0.5, 0.23)
        # Uneven grilled edges and browned tops
        rng = Rng(12)
        for i in range(3):
            with m.at(
                [rng.uniform(-0.006, 0.006), 0.012 + i * 0.018, rng.uniform(-0.004, 0.004)], ry(92 * i)
            ):
                a = np.arange(18) * 2 * pi / 18
                j = rng.uniform(0.97, 1.035, 18)
                rows = []
                cs = []
                for y, r, c in [
                    (0, 0.073, "a85923"),
                    (0.004, 0.082, "e1903c"),
                    (0.011, 0.085, "ffc171"),
                    (0.017, 0.081, "f6b358"),
                    (0.02, 0.074, "b86820"),
                    (0.021, 0.049, "d58937"),
                    (0.0215, 0.001, "dc8b38"),
                ]:
                    rows.append(
                        np.stack([j * r * np.sin(a), y + j * 0.001 * np.cos(a * 5), j * r * np.cos(a)], 1)
                    )
                    cs.append(col(c))
                m.rings(A(rows), A(cs), "bread", 0.47, 0.06)
        # A thin asymmetric pool, spilling over one edge and into the plate.
        a = np.arange(28) * 2 * pi / 28
        f = 0.057 + 0.009 * np.sin(a * 5) + 0.005 * np.sin(a * 9)
        f += 0.023 * np.exp(-(((a - 5.6) / 0.35) ** 2))
        f += 0.016 * np.exp(-(((a - 2.5) / 0.28) ** 2))
        p = []
        for k, h in [(1, 0.068), (0.91, 0.070), (0.45, 0.071), (0, 0.071)]:
            p.append(np.stack([f * np.sin(a) * k, h + 0 * a, f * np.cos(a) * k], 1))
        m.rings(A(p), "a65310", "grain", 0.81, 0.89, tile=(1, 0.5))
        for ang, l in [(-43, 1.0), (-32, 0.58), (139, 0.56)]:
            with m.at(O, ry(ang)):
                p = A(
                    [
                        [0, 0.070, 0.036],
                        [0.002, 0.070, 0.072],
                        [0.001, 0.067, 0.08],
                        [0, 0.061, 0.084],
                        [-0.001, 0.052, 0.085],
                        [0, 0.041, 0.086],
                        [0.001, 0.032, 0.086],
                        [0.002, 0.023, 0.087],
                        [0, 0.014, 0.091],
                        [0.004, 0.012, 0.097],
                    ]
                )
                rings = []
                for i, (q, r) in enumerate(
                    zip(p, [0.015, 0.012, 0.009, 0.007, 0.007, 0.006, 0.005, 0.004, 0.005, 0.011])
                ):
                    u = np.arange(8) * 2 * pi / 8
                    rings.append(
                        q
                        + (r * l * np.sin(u))[:, None] * X
                        + (0.002 * np.cos(u))[:, None] * (Y if i < 2 or i > 7 else Z)
                    )
                m.rings(A(rings[: round(10 * l)]), "90400a", "grain", 0.52, 0.6)
        m.ball([-0.065, 0.012, 0.07], [0.022, 0.002, 0.015], "9f4b0b", "grain", 11, spec=0.48)
        m.box([0, 0.077, 0], [0.042, 0.013, 0.035], "ffde74", "grain", 3, 0.25, rot=ry(32))
        for x, z in [
            (0.079, 0.055),
            (0.087, 0.039),
            (0.06, 0.08),
            (0.076, 0.071),
            (-0.044, 0.089),
            (-0.086, 0.051),
            (0.093, 0.069),
            (-0.005, -0.041),
            (-0.03, -0.029),
            (-0.026, -0.048),
        ]:
            y = 0.08 if z < 0.045 and x < 0 else 0.022
            m.ball([x, y, z], 0.010, "47435b", "bread", 8, spec=0.42)
    with m.at([-0.538, 0.003, 0.649], ry(-10)):
        m.box(O, [0.114, 0.005, 0.234], "ddc69e", "canvas", 1.8)
        for i in [-1, 1]:
            m.box([i * 0.043, 0.003, 0], [0.004, 0.001, 0.234], "a5432b", "canvas")
        m.tube(
            [
                [0, 0.008, 0.093],
                [0, 0.009, 0.086],
                [0, 0.01, -0.034],
                [0, 0.017, -0.049],
                [0, 0.014, -0.066],
            ],
            [0.005, 0.008, 0.004, 0.006, 0.011],
            "ffefe0",
            "iron",
            7,
            0.46,
            1.6,
        )
        for i in range(4):
            x = (i - 1.5) * 0.006
            m.tube(
                [[x, 0.014, -0.065], [x, 0.009, -0.078], [x, 0.012, -0.103]],
                [0.0024, 0.0019, 0.0007],
                "ffffff",
                "iron",
                5,
                0.6,
                1.7,
            )
    # Diner syrup carafe with chrome lever cap
    with m.at([-0.07, 0.001, 0.744], ry(-19)):
        m.lathe(
            O,
            [
                (0, 0.002),
                (0, 0.047),
                (0.007, 0.054),
                (0.015, 0.054),
                (0.116, 0.042),
                (0.133, 0.036),
                (0.14, 0.034),
            ],
            "923f10",
            "grain",
            14,
            0.55,
            0.71,
        )
        for y, r in [(0.005, 0.054), (0.015, 0.054), (0.116, 0.042)]:
            m.lathe(O, [(y, r), (y + 0.002, r + 0.001)], "c97b36", "iron", 14, 0.62, 0.49)
        m.lathe(
            O,
            [(0.127, 0.039), (0.135, 0.044), (0.16, 0.044), (0.17, 0.041), (0.179, 0.028), (0.18, 0.001)],
            "fff7db",
            "iron",
            14,
            0.33,
            1.5,
        )
        m.box([-0.039, 0.157, 0], [0.043, 0.018, 0.038], "e4d5b8", "iron", 2, 1.5)
        m.tube(
            [
                [0.037, 0.149, 0],
                [0.069, 0.142, 0],
                [0.082, 0.125, 0],
                [0.08, 0.069, 0],
                [0.067, 0.053, 0],
                [0.044, 0.05, 0],
            ],
            0.009,
            "423125",
            "iron",
            8,
            0.54,
            0.4,
        )
        m.box([0.044, 0.182, 0], [0.066, 0.008, 0.02], "ac8c7a", "iron", 3, 1.5, rot=rz(15))


def tree(seed):
    rng = Rng(seed)
    im = Image.new("RGBA", (330, 640))
    d = ImageDraw.Draw(im)
    d.line([(165, 638), (165, 39)], fill="#232439", width=14)
    for t in np.arange(0.88, 0.04, -0.016):
        y = t * 610
        rad = 170 * t**0.77
        for s in [1, -1]:
            x0 = 165 + rng.normal(0, 4)
            l = rad * rng.uniform(0.51, 1.0)
            dy = rng.uniform(0.15, 0.56) * l

            def branch(u):
                return x0 + s * l * u, y + dy * (1 - (u - 1) ** 2)

            v = rng.uniform(0.6, 1.13)
            for j in range(25):
                a = j / 25
                x, h = branch(a)
                f = rng.uniform(0.39, 0.95) * (1 - 0.65 * a) * (28 + t * 43)
                q = tuple(np.uint8(A([28, 44, 64]) * v * rng.uniform(0.78, 1.27)))
                d.polygon([(x - 8, h - 9), (x + s * 14, h + f), (x + 9, h - 7)], q)
                d.line([(x, h), (x + s * 18, h + f * 0.71)], q, width=5)
            if rng.random() < 0.97:
                for i in range(15):
                    x, h = branch(rng.uniform(0.05, 0.93))
                    r = rng.uniform(4, 14) * (0.45 + t)
                    q = tuple(np.uint8(A([153, 174, 206]) * v * rng.uniform(0.72, 1.11)))
                    d.ellipse((x - r * 1.55, h - 8 - r, x + r * 1.55, h - 8 + r), q)
    return resize(np.float32(im) / 255, 144, 288, cv.INTER_AREA)


def outside(m, art):
    rng = Rng(9845)
    for i in range(3):
        art["fir" + str(i)] = tree(i)
    # Snow and rolling hills
    art["sky"] = (
        np.linspace([0.135, 0.17, 0.36], [0.52, 0.58, 0.81], 128)[:, None, :]
        + 0.04 * aged(128)[:, :, None]
    )
    m.quad([[-44, -4, -25], [47, -4, -25], [47, 14, -25], [-44, 14, -25]], "ffffff", "sky", spec=-1)
    m.box([7, -0.98, -7.5], [25, 0.4, 13.4], "a3badf", "stucco", 0.18)
    for z in [-15, -10, -6, -4.7, -3.25]:
        for x in np.arange(-1, 24, -z * 0.14):
            x += rng.uniform(-0.22, 0.22)
            h = rng.uniform(2.0, 5.0) if z < -5 else rng.uniform(1.73, 2.48)
            if z >= -10 and x > 2.13 and x < 13.0:
                continue
            w = h * 0.255
            m.quad(
                [[x - w, -0.8, z], [x + w, -0.8, z], [x + w, h - 0.8, z], [x - w, h - 0.8, z]],
                [0.87, 0.94, 1.04],
                "fir" + str(rng.integers(3)),
            )
    for x, z, h in [
        (2.66, -3.77, 2.74),
        (3.33, -5.62, 3.27),
        (4.14, -6.7, 3.23),
        (4.40, -4.4, 2.74),
        (2.01, -1.44, 1.3),
    ]:
        w = h * 0.207
        m.quad(
            [[x - w, -0.78, z], [x + w, -0.78, z], [x + w, h - 0.78, z], [x - w, h - 0.78, z]],
            [0.94, 0.95, 1.04],
            "fir" + str(rng.integers(3)),
        )
    # Chalet in the distance with two lights on.
    with m.at([12.78, -0.91, -10.16], ry(-33)):
        m.box([0, 0.922, 0], [4.0, 1.844, 2.4], "414359", "planks", 0.43)
        m.quad(
            [[-2, 1.84, 1.202], [2, 1.84, 1.202], [0, 3.12, 1.202], [0, 3.12, 1.202]],
            "41435e",
            "planks",
            tile=(1, 1),
        )
        for s in [-1, 1]:
            m.box([s * 1.16, 2.363, 0], [2.84, 0.16, 3.04], "262539", "walnut", rot=rz(-s * 33))
            m.box([s * 1.16, 2.51, 0], [2.84, 0.235, 3.08], "acbee5", "stucco", rot=rz(-s * 33))
        m.box([1.32, 2.55, 0.0], [0.34, 1.55, 0.32], "343142", "stucco")
        for x, y in [(-1.28, 1.0), (0.08, 1.0), (1.25, 1.0), (0.04, 2.236)]:
            m.box([x, y, 1.24], [0.64, 0.76, 0.09], "1f2130", "walnut")
            m.box([x, y, 1.30], [0.49, 0.61, 0.04], [1.12, 0.637, 0.239], "stucco", 1.7, -1)
            m.box([x, y, 1.34], [0.047, 0.68, 0.043], "342831")
            m.box([x, y + 0.08, 1.34], [0.52, 0.046, 0.043], "312839")
            m.box([x, y - 0.34, 1.35], [0.73, 0.088, 0.14], "adbedb")
    for x in np.arange(-0.5, 5, 0.82):
        m.box([x, -0.31, -1.59], [0.093, 1, 0.12], "504c60", "walnut")
        m.ball([x, 0.19, -1.59], [0.076, 0.05, 0.095], "b4c7ef")
    m.box([2, -0.04, -1.616], [6, 0.099, 0.08], "585872", "walnut")
    m.box([2, 0.015, -1.616], [6, 0.043, 0.09], "acbfe1")


_SNOW = None


def _snow_data():
    global _SNOW
    if _SNOW is None:
        rng = Rng(8)
        n = 3800
        x = rng.uniform(0.7, 6.4, n)
        y = rng.uniform(0, 3.7, n)
        z = rng.uniform(-5.0, -0.78, n)
        fall = rng.uniform(0.33, 0.725, n)
        r = rng.uniform(0.0022, 0.0094, n)[:, None, None]
        c = (rng.uniform(0.72, 1.13, n)[:, None] * [0.82, 0.89, 1.0]).repeat(4, 0)
        offs = A([[-1.1, 0, -0.46], [0, -1.48, 0], [1.1, 0, 0.46], [0, 1.48, 0]])
        f4 = np.arange(n * 4).reshape(-1, 4)
        f = np.vstack([f4[:, [0, 1, 2]], f4[:, [0, 2, 3]]])
        uv = np.tile(uvquad(), (n, 1))[f]
        rgb = (np.array(c) * np.ones(3))[f]
        rest = np.empty((len(f), 3, 6), np.float32)
        rest[:, :, 0:2] = uv
        rest[:, :, 2:5] = rgb
        rest[:, :, 5] = -1.0
        roffs = r * offs
        y29 = y * 29
        _SNOW = (x, y, z, fall, y29, roffs, rest)
    return _SNOW


def snow(m, t):
    x, y, z, fall, y29, roffs, rest = _snow_data()
    p = np.stack(
        [
            x + 0.091 * t + 0.049 * np.sin(y29 + t * 2.0),
            (y - t * fall) % 3.7 - 0.95,
            z,
        ],
        axis=1,
    )
    q = p[:, None, :] + roffs
    q0, q1, q2, q3 = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    face = np.concatenate([cross_fast(q1 - q0, q2 - q0), cross_fast(q2 - q0, q3 - q0)], axis=0)
    face = face / (np.sqrt(np.sum(face * face, axis=1, keepdims=True)) + 1.0e-12)
    RT = m.rot.T
    tq = q.reshape(-1, 3) @ RT + m.pos
    tq4 = tq.reshape(-1, 4, 3)
    pos = np.concatenate(
        [
            np.stack([tq4[:, 0], tq4[:, 1], tq4[:, 2]], axis=1),
            np.stack([tq4[:, 0], tq4[:, 2], tq4[:, 3]], axis=1),
        ],
        axis=0,
    )
    nrm = face @ RT
    v = np.empty((len(rest), 3, 12), np.float32)
    v[:, :, :3] = pos
    v[:, :, 3:6] = nrm[:, None, :]
    v[:, :, 6:12] = rest
    m.batches["flat"].append(v.reshape(-1, 12))
