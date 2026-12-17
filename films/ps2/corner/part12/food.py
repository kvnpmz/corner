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
    b.grid(A(rows) + P, [1.17, 1.15, 1.03], "doublePaper")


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
    stock = noise(im)
    register("paper", stock)
    sign("special", "DOUBLE", "#a62714", "#fff4af", "S P E C I A L")
    sign("logo", "SUNBIRD", "#aa311a", "#ffdf8b", "D R I V E - I N    •    1 9 6 2")

    for t, label, width, height, mid in [
        ("singlePaper", "logo", 370, 54, 221),
        ("doublePaper", "special", 300, 67, 224),
    ]:
        paper = stock.resize((2048, 512), Image.Resampling.BICUBIC)
        tex = textures[label]
        ink = Image.frombytes("RGBA", tex.size, tex.read()).convert("RGB")
        ink = ink.resize((width, height), Image.Resampling.LANCZOS).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        for x in (0, 1024, 2048):
            paper.paste(ink, (x - width // 2, mid - height // 2))
        register(t, paper)


def sack(b, P, t):
    base = A([[-1, -1], [0, -1], [1, -1], [0.82, 0], [1, 1], [0, 1], [-1, 1], [-0.82, 0], [-1, -1]])
    rings = []
    for i, (y, w, d) in enumerate(
        [
            (-0.129, 0.082, 0.059),
            (-0.115, 0.086, 0.063),
            (-0.035, 0.086, 0.061),
            (0.014, 0.087, 0.062),
            (0.053, 0.084, 0.059),
            (0.093, 0.081, 0.038),
            (0.108, 0.082, 0.013),
            (0.122, 0.082, 0.014),
            (0.119, 0.081, 0.018),
            (0.101, 0.082, 0.018),
        ]
    ):
        x, z = base.T
        stress = ease(t, -182, -174) - ease(t, -126, -114)
        rings.append(
            np.stack(
                [
                    w * x,
                    y + 0.003 * np.cos(6 * x + i * z) + 0.009 * stress * x * max(0, y / 0.122),
                    d * z + 0.002 * np.sin(4 * x + 3 * i),
                ],
                1,
            )
        )
    b.grid(A(rings) + P, [1.1, 0.769, 0.468], "kraft")
    box(b, P + [0, -0.125, 0], [0.081, 0.003, 0.058], buff, "kraft")
    for s in [-1, 1]:
        panel(b, P + [0, -0.002, 0.064 * s], 0.073, 0.029, rot(0, 90 - 90 * s), "logo", m=10)
        for y in [-0.09, -0.081]:
            box(b, P + [0, y, 0.063 * s], [0.083, 0.002, 0.001], red)
    for i in range(2):
        box(b, P + [0, -0.089 + i * 0.067, 0], [0.069, 0.032, 0.054], cream, "paper")


