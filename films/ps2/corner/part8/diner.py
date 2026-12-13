"""Sunbird Drive-In. Metric, +Z down the lane, X toward the counter."""

from coupe import *
from motion import *
from PIL import ImageEnhance

red = [0.88, 0.193, 0.115]
buff = [1, 0.82, 0.52]
green = [0.058, 0.31, 0.267]
steel = [0.692, 0.65, 0.57]
black = [0.112, 0.103, 0.102]
cream = [1, 0.939, 0.8]


def font(n, serif=False):
    return ImageFont.truetype(
        "/usr/share/fonts/TTF/DejaVu" + ("Serif" if serif else "SansCondensed") + "-Bold.ttf", n
    )


def burger(b, P, double=True, wrapped=True, openby=1):
    # Build from the bottom up. Toast darkens along each contact ring.
    a = np.linspace(-pi, pi, 17)

    def rings(rows, texture, seed=0):
        q = []
        colors = []
        for y, r, c in rows:
            radius = r * (1 + 0.026 * np.sin(a * 5 + seed) + 0.015 * np.cos(3 * a + seed))
            q.append(
                np.stack(
                    [
                        radius * np.sin(a),
                        y + (0.0013 + seed * 0.00023) * np.sin(3 * a + seed),
                        radius * np.cos(a),
                    ],
                    1,
                )
            )
            colors.append(np.tile(c, (len(a), 1)))
        b.grid(A(q) + P, A(colors), texture)

    def heel(y):
        rings(
            [
                (y, 0, [0.51, 0.26, 0.09]),
                (y + 0.001, 0.051, [0.75, 0.31, 0.08]),
                (y + 0.005, 0.06, [1.2, 0.56, 0.17]),
                (y + 0.018, 0.061, [1.24, 0.74, 0.35]),
                (y + 0.022, 0.057, [1.1, 0.65, 0.28]),
                (y + 0.023, 0.049, [1.18, 0.77, 0.42]),
                (y + 0.023, 0, [0.83, 0.4, 0.092]),
            ],
            "toast",
        )

    heel(-0.049)
    for i in range(1 + int(double)):
        y = -0.023 + i * 0.024
        rings(
            [
                (y - 0.003, 0, black),
                (y - 0.003, 0.061, [0.34, 0.13, 0.061]),
                (y + 0.004, 0.065, [0.66, 0.284, 0.122]),
                (y + 0.013, 0.064, [0.496, 0.188, 0.088]),
                (y + 0.017, 0.059, [0.29, 0.101, 0.04]),
                (y + 0.018, 0, black),
            ],
            "sear",
            3 + i,
        )
        u = a + 0.22 + i
        l = 0.058 / np.maximum(abs(np.sin(u)), abs(np.cos(u)))
        v = np.maximum(l - 0.062, 0)
        rows = []
        for r, h in [
            (l - v * 0.62, y + 0.015 - v),
            (l - 0.7 * v, y + 0.019 - v),
            (0.055, y + 0.021 + 0.0 * v),
            (0, y + 0.021 + 0.0 * v),
        ]:
            rows.append(np.stack([r * np.sin(a), h + 0.002 * np.sin(5 * u), r * np.cos(a)], 1))
        b.grid(A(rows) + P, [1.32, 0.69, 0.052], "toast", 25)
    for i in range(7):
        t = i * 2 * pi / 7
        ball(
            b,
            P + [0.047 * sin(t), y + 0.024, 0.047 * cos(t)],
            [0.019, 0.006, 0.02],
            [0.59, 0.65, 0.134],
            "sear",
            res=8,
            R=rot(7, i * 51, 9),
        )
    if double:
        heel(0.031)
    else:
        rings(
            [
                (0.006, 0.046, [0.703, 0.33, 0.092]),
                (0.009, 0.062, [1.21, 0.791, 0.432]),
                (0.021, 0.063, [1.32, 0.696, 0.241]),
                (0.033, 0.055, [1.27, 0.534, 0.144]),
                (0.041, 0.039, [1.14, 0.478, 0.128]),
                (0.045, 0, [0.942, 0.36, 0.093]),
            ],
            "toast",
        )
        for i in range(21):
            r = 0.049 * np.sqrt(i / 21)
            t = i * 2.4
            ball(
                b,
                P + [r * sin(t), 0.046 - 0.011 * (r / 0.05) ** 2, r * cos(t)],
                [0.0018, 0.0013, 0.0034],
                cream,
                res=4,
                R=rot(0, 97 * i),
            )
    if not wrapped:
        return
    a = np.linspace(-pi, pi, 29)
    rows = []
    for y, r in [
        (-0.052, 0),
        (-0.052, 0.054),
        (-0.045, 0.072),
        (-0.021, 0.074),
        (0.01, 0.079),
        (0.021, 0.083),
        (0.028, 0.082),
    ]:
        rr = r * (1 + np.sin(11 * a + y * 75) * 0.043)
        wave = max(0, (y + 0.04) / 0.068)
        h = (
            y
            + (0.01 * np.cos(5 * a) + 0.006 * np.sin(11 * a) - openby * 0.052 * (0.6 - 0.4 * np.cos(a)))
            * wave
        )
        rows.append(np.stack([np.sin(a) * rr, h, np.cos(a) * rr], 1))
    b.grid(A(rows) + P, [1.17, 1.15, 1.03], "paper")
    panel(b, P + [0, -0.032, -0.078], 0.03, 0.011, rot(0, 180), "special", m=10)


def paper_art():
    rng = np.random.default_rng(312)

    def noise(im, n=0.05):
        a = A(im.convert("RGB")) * rng.normal(1, n, (im.height, im.width, 1))
        return Image.fromarray(np.uint8(np.clip(a, 0, 255)))

    for name, k in [("toast", 0.134), ("sear", 0.302), ("kraft", 0.052)]:
        register(name, noise(Image.new("RGB", (192, 96), "#e9e6e4"), k))
    im = Image.new("RGB", (512, 256), "#ffeac7")
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(22):
        x, y = rng.integers(0, [512, 256])
        d.ellipse((x, y, x + 57, y + 49), (148, 74, 17, 33))
    for x in range(11):
        for y in range(5):
            d.rectangle((x * 50, y * 50, x * 50 + 24, y * 50 + 24), fill=(211, 57, 21, 162))
    register("paper", noise(im))
    sign("special", "DOUBLE", "#a62714", "#fff4af", "S P E C I A L")
    sign("logo", "SUNBIRD", "#aa311a", "#ffdf8b", "D R I V E - I N    •    1 9 6 2")
    sign("collect", "PICK UP", "#065548", "#fff5ca")
    sign("tap", "TAP", "#183932", "#abf6a4")
    im = Image.new("RGB", (424, 652), "#fcf9ed")
    d = ImageDraw.Draw(im)
    d.text((212, 62), "SUNBIRD", font=font(65, True), anchor="mm", fill="#29262b")
    for i, s in enumerate(
        [
            "D R I V E - I N",
            "-------------------",
            "ORDER  048   LANE 1",
            "3 CHEESE      11.85",
            "1 DOUBLE       5.95",
            "  + PICKLES",
            "  2 BOTTOM BUNS",
            "-------------------",
            "ITEMS 4       17.80",
            "PAID           CARD",
            "      THANK YOU",
        ]
    ):
        d.text(
            (212, 121 + i * 43),
            s,
            font=ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf", 31),
            anchor="mm",
            fill="#393337",
        )
    for x in range(54, 370, 6):
        d.rectangle((x, 586, x + rng.integers(1, 6), 621), fill="#211e21")
    register("till", noise(im, 0.026))
    im = Image.new("RGB", (384, 456), "#78655b")
    d = ImageDraw.Draw(im)
    for i in range(19, 375, 15):
        for j in range(12, 443, 14):
            d.ellipse((i, j, i + 10, j + 12), fill="#ae8970")
            d.ellipse((i, j, i + 10, j + 10), fill="#170e10")
    for i in range(130):
        x, y = rng.integers(0, [384, 456])
        d.line((x, y, x + 4, y + 1), fill="#bf9e7c")
    register("grille", noise(im, 0.13))
    # Photograph the actual models against painted menu stock.
    im = Image.new("RGB", (640, 864), "#ffdf97")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 640, 146), fill="#ae301c")
    d.text((320, 74), "SUNBIRD", font=font(102, True), anchor="mm", fill="#fff3cf")
    for j, (s, v) in enumerate([("CLASSIC", "3.95"), ("DOUBLE", "5.95")]):
        b = Batch()
        burger(b, A([0, 0, 0]), bool(j), False)
        sc = Screen(350, 308, 4)
        shadow.cast(b, [0, 0, 0])
        sc.start()
        sc.fb.clear(1, 0.876, 0.592, 1)
        camera([0.12, 0.062, 0.25], A([0, 0, 0]), 33, 350 / 308)
        b.draw()
        im.paste(sc.read(), (0, 150 + j * 308))
        b.release()
        d.text((478, 248 + 308 * j), s, font=font(54), anchor="mm", fill="#442018")
        d.text((478, 320 + 308 * j), v, font=font(74), anchor="mm", fill="#b23118")
    d.rectangle((0, 766, 640, 864), fill="#175947")
    d.text((320, 815), "ORDER HERE", font=font(57), anchor="mm", fill="#fff2d1")
    register("menu", noise(im))


Z = 9.65


def location():
    b = Batch()
    R = rot(0, -90)

    def wall(x, y, z, w, h, l, c, t="stucco", m=5):
        box(b, [x, y, z], [w, h, l], c, t, m)

    wall(0, 0.017, 6, 3.6, 0.011, 21, [0.347, 0.32, 0.314], "sidewalk")
    for j in range(39):
        z = j - 10
        x = -1.36 + 1.36 * ease(z, 0.15, 4.93)
        wall(x + 1.22, 0.083, z, 0.132, 0.069, 0.505, buff if j % 2 else red, "sidewalk")
        wall(x - 1.59, 0.032, z, 0.036, 0.002, 0.495, cream)
    for z in [-3, 3, 7, 13]:
        x = -1.36 + 1.36 * ease(z, 0.15, 4.93)
        wall(x, 0.034, z, 0.078, 0.003, 0.48, cream)
        for s in [-1, 1]:
            box(b, [x + s * 0.16, 0.035, z + 0.31], [0.065, 0.003, 0.28], cream, R=rot(0, -s * 40))
    # curb island and order station
    wall(0.46, 0.065, 0.16, 0.56, 0.063, 1.28, [0.77, 0.64, 0.56], "sidewalk")
    wall(0.38, 1.21, 0.63, 0.082, 0.733, 0.523, green)
    panel(b, [0.29, 1.22, 0.63], 0.489, 0.688, R, "menu", m=10)
    wall(0.021, 0.57, -0.152, 0.119, 0.57, 0.166, black)
    wall(-0.01, 1.106, -0.152, 0.142, 0.259, 0.172, red)
    wall(-0.15, 1.14, -0.152, 0.009, 0.184, 0.143, black)
    panel(b, [-0.164, 1.14, -0.152], 0.129, 0.154, R, "grille")
    wall(-0.038, 1.38, -0.152, 0.189, 0.024, 0.215, green)
    wall(-0.16, 0.922, -0.152, 0.012, 0.015, 0.054, [0.51, 0.99, 0.32], "", 6)
    for z in [-1.1, 1.4]:
        tube(b, [[-0.11, 0.12, z], [-0.11, 0.75, z]], 0.071, buff)
        ball(b, [-0.11, 0.75, z], 0.071, buff, res=8)
    # counter, canopy, fluted tiles and dining room
    for z, dz in [(6.49, 2.54), (12.71, 2.44)]:
        wall(1.55, 1.77, z, 0.222, 1.77, dz, buff)
        wall(1.31, 0.43, z, 0.064, 0.424, dz, green, "st_brick")
        for j in range(3):
            off = z + (j - 1) * 1.48
            wall(1.29, 1.67, off, 0.035, 0.762, 0.661, [0.22, 0.38, 0.384], "st_window_upper", 11)
            wall(1.24, 1.65, off, 0.037, 0.036, 0.704, red)
    wall(1.57, 0.428, Z, 0.248, 0.427, 0.63, green, "st_brick")
    wall(1.37, 0.844, Z, 0.276, 0.042, 0.765, steel, "", 7)
    wall(1.48, 2.66, Z, 0.13, 0.68, 0.68, buff)
    for z in (Z - 0.615, Z + 0.615):
        wall(1.285, 1.426, z, 0.074, 0.58, 0.032, steel, "", 7)
    wall(1.24, 2.31, Z, 0.036, 0.187, 0.6, red)
    panel(b, [1.19, 2.31, Z], 0.56, 0.166, R, "collect", m=10)
    for y, c in [(2.73, red), (2.85, buff), (2.97, red)]:
        wall(0.39, y, 9.55, 1.15, 0.063, 5.65, c)
    for z in [5, 8, 11, 14]:
        wall(0.12, 2.642, z, 0.19, 0.022, 0.57, [1, 0.92, 0.71], "", 6)
    wall(3.77, 1.4, Z, 0.05, 1.55, 2.63, [0.83, 0.697, 0.49], "st_brick")
    wall(2.82, 0.55, Z, 1.05, 0.35, 2.12, steel, "", 7)
    for j in range(-4, 5):
        wall(3.26, 1.09, Z + 0.4 * j, 0.197, 0.19, 0.172, [0.343, 0.256, 0.18], "", 7)
        wall(3.0, 1.23, Z + 0.4 * j, 0.064, 0.036, 0.135, [1, 0.53, 0.14], "", 6)
        wall(2.93, 1.84, Z + 0.4 * j, 0.28, 0.17, 0.198, black)
        panel(b, [2.64, 1.84, Z + 0.4 * j], 0.19, 0.155, R, "menu", m=10)
    # Payment reader within reach.
    wall(1.125, 0.934, Z + 0.23, 0.039, 0.078, 0.067, black, "")
    panel(b, [1.082, 0.94, Z + 0.23], 0.058, 0.05, R, "tap", m=10)
    return b


def hatch():
    b = Batch()
    for y in [0.921, 1.954, 1.55]:
        box(b, [1.29, y, Z], [0.031, 0.024, 0.59], steel, m=7)
    box(b, [1.307, 1.436, Z], [0.009, 0.5, 0.55], [0.31, 0.45, 0.46], "st_window_upper", 11)
    for s in [-1, 1]:
        box(b, [1.29, 1.437, Z + 0.555 * s], [0.037, 0.53, 0.028], steel, m=7)
    return b


def wagon():
    b = Batch()
    for y, w, h, l, c in [
        (0.32, 0.855, 0.129, 1.79, black),
        (0.58, 0.858, 0.23, 1.806, green),
        (0.94, 0.78, 0.191, 1.48, black),
        (1.11, 0.743, 0.247, 1.4, [0.25, 0.355, 0.37]),
        (1.374, 0.774, 0.046, 1.451, buff),
    ]:
        box(b, [0, y, 0], [w, h, l], c, "stucco")
    box(b, [0, 0.388, -1.84], [0.84, 0.065, 0.042], steel, m=7)
    panel(b, [0, 0.592, -1.814], 0.206, 0.068, rot(0, 180), "address", m=10)
    for s in [-1, 1]:
        box(b, [0.69 * s, 0.625, -1.827], [0.125, 0.134, 0.028], red)
        for z in [-1.15, 1.15]:
            tube(b, [[0.672 * s, 0.29, z], [0.871 * s, 0.29, z]], 0.286, black, res=16)
            ball(b, [0.861 * s, 0.29, z], [0.024, 0.199, 0.199], steel, res=8)
        for z in [-1.426, 0, 1.426]:
            box(b, [s * 0.748, 1.097, z], [0.049, 0.284, 0.057], green)
    return b
