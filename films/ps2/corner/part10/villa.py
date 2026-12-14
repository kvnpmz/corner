"""Villa Rosa. Limestone loggia, courtyard, guest book and garden ceremony."""

from food import *
from scipy.ndimage import gaussian_filter
from PIL import ImageFilter
from functools import lru_cache

stone = A([1.033, 0.866, 0.653])
oak = A([0.351, 0.175, 0.099])
brass = A([0.92, 0.635, 0.234])
rose = A([0.982, 0.316, 0.367])
ivory = A([1.14, 1.076, 0.934])
leaves = A([0.204, 0.427, 0.171])


def materials():
    gen = np.random.default_rng(303)
    v, u = np.mgrid[:512, :512] / 512
    grit = gen.normal(size=u.shape)
    cloud = gaussian_filter(grit, 16, mode="wrap") * 48
    stonegrain = 0.861 + 0.055 * cloud + 0.053 * grit + 0.062 * np.sin(41 * u + 22 * v + 0.67 * cloud)

    def reg(n, a):
        register(n, Image.fromarray(np.uint8(np.clip(a * 255, 0, 255))))

    reg("stone", stonegrain)
    x = (u * 3 + np.floor(v * 4) * 0.5) % 1
    y = v * 4 % 1
    d = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
    reg(
        "tile",
        (
            stonegrain
            - 0.29 * (d < 0.009)
            + 0.075 * (d < 0.025)
            + 0.052 * np.cos(np.floor(u * 3 + np.floor(v * 4) * 0.5) * 5 + np.floor(v * 4) * 8)
        ),
    )
    reg(
        "wood",
        0.8 + 0.064 * grit + 0.08 * np.sin(u * 61 + np.sin(v * 14) + cloud * 2) + 0.026 * np.sin(u * 188),
    )
    # A cluster of leaves painted into an alpha-tested branch.
    im = Image.new("RGBA", (384, 384))
    draw = ImageDraw.Draw(im)
    for j in range(24):
        x, y = gen.uniform(56, 328, 2)
        draw.line([(185, 225), (x, y)], (102, 84, 36), 3)
        for i in range(10):
            a = gen.uniform(-pi, pi)
            dx, dy = cos(a), sin(a)
            r = gen.uniform(23, 58)
            q = gen.uniform(0.6, 1.26) * (1.21 - 0.53 * y / 384)
            draw.polygon(
                [
                    (x, y),
                    (x + r * (dx * 0.54 - dy * 0.25), y + r * (dy * 0.54 + dx * 0.25)),
                    (x + r * dx, y + r * dy),
                    (x + r * (dx * 0.5 + dy * 0.24), y + r * (dy * 0.5 - dx * 0.24)),
                ],
                tuple(int(c * q) for c in [96, 141, 46]),
            )
            draw.line([(x, y), (x + r * dx * 0.76, y + r * dy * 0.76)], (135, 158, 66), 1)
    register("sprig", im)
    im = Image.new("RGB", (640, 846), "#1b4640")
    dr = ImageDraw.Draw(im)
    for q in [19, 27]:
        dr.rounded_rectangle(
            [q, q, 640 - q, 846 - q], radius=280 if q == 19 else 271, outline="#f4ce8b", width=4
        )
    for i, (txt, s) in enumerate(
        [("WELCOME", 54), ("T O   T H E", 34), ("Wedding", 103), ("✦", 67), ("VILLA ROSA", 40)]
    ):
        dr.text(
            (320, [240, 320, 406, 527, 622][i]),
            txt,
            font=ImageFont.truetype(
                "/usr/share/fonts/TTF/DejaVuSerif-Italic.ttf"
                if i == 2
                else "/usr/share/fonts/TTF/DejaVuSans.ttf",
                s,
            ),
            anchor="mm",
            fill="#ffe1a1" if i != 2 else "#fff3df",
        )
    register("welcome", im)
    sign("plate", "1427", "#302728", "#fff0de")
    im = Image.new("RGB", (768, 432), "#f4e1bf")
    d = ImageDraw.Draw(im)
    for u in (0, 384):
        d.text((u + 192, 38), "Guest Book", anchor="mm", fill="#693e24", font=font(34, True))
        for i in range(9):
            y = 100 + 34 * i
            d.line((u + 35, y, u + 350, y), "#ae7648", 2)
            if u and i > 3:
                continue
            d.line(
                [(u + 50 + j * 4, y - 8 + gen.integers(-12, 7)) for j in range(gen.integers(27, 57))],
                fill="#4d413c",
                width=3,
            )
    register("register", im)


def blossom(b, p, r, c, seed=2, detail=0):
    # Folded rosette with an inner corolla, centres staggered in depth.
    a = np.linspace(0, 2 * pi, 9) + seed
    R = rot(46 * sin(seed * 6), seed * 200, 35 * cos(seed * 11))
    rows = []
    for t, h in [(0, -0.68), (0.86, -0.19), (1, 0.35), (0.59, 0.29), (0.61, 0.65), (0.29, 0.67), (0, 0.35)]:
        rows.append(np.stack([t * np.sin(a), h + 0.17 * np.sin(3 * a + 4 * t), t * np.cos(a)], 1))
    q = A(rows) @ R.T * r + p
    b.grid(
        q,
        A(c) * np.broadcast_to(A([0.64, 0.84, 1.23, 1.05, 0.79, 1.2, 0.55])[:, None, None], q.shape),
        "twill",
        3,
    )
    if detail:
        a = np.linspace(-2.86, pi * 2, 14)
        tube(
            b,
            A([np.sin(a) * 0.46, 0.72 + 0.075 * np.sin(a * 4), np.cos(a) * 0.46]).T @ R.T * r + p,
            0.09 * r,
            A(c) * 1.15,
            res=4,
        )


def spray(b, p, r, seed, n=9, stems=False):
    rng = np.random.default_rng(seed)
    for j in range(n):
        a = j * 2.4
        rad = np.sqrt((j + 0.25) / n)
        h = 0.94 - 0.66 * rad**2
        x = r * rad * sin(a)
        z = r * rad * cos(a)
        pos = A(p) + [x, r * h, z]
        if stems:
            tube(b, [p + [0, -0.19, 0], p, pos], 0.003, leaves, res=4)
        blossom(
            b,
            pos,
            r * (0.32 if n > 13 else 0.401),
            [ivory, rose, ivory, [1.22, 0.647, 0.384], [1.15, 0.69, 0.648]][j % 5],
            j + seed,
            stems,
        )
        if j % 2 == 0:
            panel(
                b,
                A(p) + [x * 1.26, 0.013, z * 1.26],
                r * 0.69,
                r * 0.54,
                rot(-32, 144 * j, 23),
                "sprig",
                [0.72, 0.96, 0.84],
                m=3,
            )


def urn(b, p, r=0.32):
    a = np.linspace(0, pi * 2, 15)
    q = A(
        [
            np.stack([np.sin(a) * x, a * 0 + y, np.cos(a) * x], 1)
            for x, y in [
                (0, 0),
                (0.67, 0),
                (0.72, 0.17),
                (0.51, 0.25),
                (0.32, 0.74),
                (0.36, 1.27),
                (0.9, 1.66),
                (1, 2.16),
                (1.06, 2.28),
                (0.94, 2.35),
                (0, 2.21),
            ]
        ]
    )
    b.grid(q * r + p, stone, "stone")
    spray(b, p + [0, 2.3 * r, 0], r * 1.32, int(abs(p[2] * 12)), 21)


def vine(b, p, q, seed):
    rng = np.random.default_rng(seed)
    for j, x in enumerate(np.linspace(p, q, max(5, int(np.linalg.norm(A(q) - p) * 8)))):
        x = x + rng.uniform(-0.18, 0.18, 3)
        panel(b, x, 0.355, 0.305, rot(-25, 116 * j, 78 * j), "sprig", [0.71, 0.83, 0.68], m=3)
        if j % 3 == 0:
            blossom(b, x + [0, -0.145, 0], 0.095, [ivory, rose, [0.81, 0.081, 0.254]][j % 5 % 3], j)


def arch(b, z, w, ceremony=False):
    for s in [-1, 1]:
        p = A([w * s, 0, z])
        for y, rx, dy in [
            (0.135, 0.208, 0.135),
            (0.32, 0.174, 0.064),
            (1.52, 0.125, 1.188),
            (2.648, 0.162, 0.129),
            (2.803, 0.216, 0.064),
        ]:
            box(b, p + [0, y, 0], [rx, dy, rx], stone, "stone", scale=2)
        for y in [0.405, 2.51, 2.748]:
            box(b, p + [0, y, 0], [0.172, 0.019, 0.17], brass, m=7)
        vine(b, p + [0, 2.77, 0], p + [0, 0.38 if ceremony else 1.89, 0], int(z * 23 + s))
        urn(b, p + ([.43*s,0,.33] if ceremony else [-.28*s,0,-.46]))
        a = np.linspace(0, 1, 10)[:, None]
        u = np.linspace(-1, 1, 14)[None, :]
        q = np.stack(
            [
                s * (w - 0.32 - a * 0.07 + 0.16 * np.sin(a * pi) + u * (0.18 + 0.136 * np.cos(6.28 * a))),
                2.923 * (1 - a) + u * 0,
                0.033 * np.cos(17 * u + a * 2) + a * 0.046 + z + 0.14 + u * 0,
            ],
            2,
        )
        b.grid(q, ivory, "silk", 23)
        tube(b, q[4], 0.017, brass, m=7, res=6)
    for dz in [-0.185, 0.185]:
        box(b, [0, 2.95, z + dz], [w + 0.44, 0.119, 0.081], oak, "wood")
    for x in np.linspace(-w, w, 11):
        box(b, [x, 3.09, z], [0.051, 0.061, 0.55], oak, "wood")
    vine(b, [-w - 0.29, 3.11, z - 0.15], [w + 0.29, 3.11, z - 0.15], int(z * 8))
    for y in [2.98, 3.19]:
        vine(b, [-w, y, z + 0.17], [w, y, z + 0.17], int(y * z * 8))
    if ceremony:
        a = np.linspace(0, pi, 33)
        q = np.stack([(w - 0.31) * np.cos(a), 2.28 + 0.66 * np.sin(a), z + 0 * a], 1)
        tube(b, q, 0.065, ivory, res=7)
        for i, p in enumerate(q):
            blossom(b, p - [0, 0, 0.098], 0.11, ivory if i % 3 else rose, i)


def build():
    materials()
    paper_art()
    b = Batch()
    box(b, [0, 0, 5], [54, 34, 56], [1, 1, 1], m=8)
    box(b, [0, -0.074, 5], [27, 0.044, 34], [0.46, 0.568, 0.206], "stone", 5, scale=33)
    box(b, [0, -0.036, 3.8], [4.58, 0.035, 11.5], [1, 0.836, 0.691], "tile", 26, scale=12)
    box(b, [0, -0.028, 13], [1.025, 0.028, 4.8], [1, 0.94, 0.793], "twill", 26, scale=9)
    for s in (-1, 1):
        for x in [1.2, 1.29, 3.98]:
            box(b, [s * x, 0.0002, 3.7], [0.021, 0.001, 11.42], oak, "wood", 26)
        box(b, [s * 4.68, 0.285, 4], [0.21, 0.31, 13], stone, "stone", 5, scale=12)
        box(b, [s * 4.68, 0.646, 4], [0.265, 0.061, 13], ivory, "stone", 5, scale=11)
    for z, w in [(3.31, 2.26), (7.92, 2.39), (16.2, 1.64)]:
        arch(b, z, w, z > 15)
    for z in (4.55, 6.55, 9.5, 11.9, 14.23):
        q = A([[x, 3.14 + 0.051 * x * x, z] for x in np.linspace(-5.4, 5.4, 20)])
        tube(b, q, 0.008, oak, res=4)
        for p in q:
            tube(b, [p, p - [0, 0.099, 0]], 0.013, oak, res=4)
            ball(b, p - [0, 0.124, 0], 0.046, [1.5, 1.163, 0.707], m=10, res=6)
    # West arcade, operable French doors and shaded salmon plaster.
    for s in (-1, 1):
        for i in range(7):
            z = -5 + i * 3.3
            xx = 5.91 * s
            box(b, [xx, 2.04, z], [0.161, 2.16, 1.652], [1.08, 0.618, 0.386], "stone", 5, scale=3)
            box(b, [xx - 0.21 * s, 1.69, z], [0.08, 1.57, 1.22], oak, "wood", 5)
            for u in (-0.49, 0.49):
                box(b, [xx - 0.297 * s, 1.65, z + u], [0.046, 1.37, 0.453], [0.227, 0.334, 0.339], m=22)
                for j in range(5):
                    box(b, [xx - 0.35 * s, 0.42 + j * 0.582, z + u], [0.04, 0.027, 0.476], oak, "wood")
                box(b, [xx - 0.368 * s, 1.56, z + u], [0.04, 1.31, 0.027], oak)
            x = s * 4.45
            box(b, [x, 1.87, z + 1.65], [0.17, 1.88, 0.17], stone, "stone", 5, scale=2)
            box(b, [x, 3.73, z], [0.961, 0.151, 1.66], oak, "wood", 5)
            for y in [0.33, 3.37]:
                box(b, [x, y, z + 1.65], [0.254, 0.151, 0.252], ivory, "stone", 5)
            ball(b, [x - 0.279 * s, 3.22, z + 1.65], [0.094, 0.159, 0.094], [1.2, 1.044, 0.664], m=10, res=7)
            vine(b, [x, 3.68, z - 1.58], [x, 3.68, z + 1.61], i + 2)
    # A vine-clad fence behind the coupe and the approach to the terrace.
    for x in range(-6, 7, 2):
        box(b, [x, 1.16, -7.93], [0.152, 1.2, 0.152], stone, "stone", 5)
        box(b, [x, 2.39, -7.93], [0.225, 0.068, 0.215], ivory, "stone")
        ball(b, [x, 2.586, -7.93], 0.155, stone, "stone", res=8)
        if x < 6:
            for y in [0.22, 1.99]:
                box(b, [x + 1, y, -7.93], [1, 0.031, 0.044], [0.126, 0.18, 0.172], m=5)
            for j in range(12):
                box(b, [x + j / 6.0, 1.11, -7.93], [0.018, 0.97, 0.019], [0.144, 0.174, 0.146], m=5)
            vine(b, [x, 0.756, -7.74], [x + 2, 0.756, -7.74], x + 22)
    # Rose petals, a scattering of leaves, low banks framing the vows.
    rng=np.random.default_rng(108)
    for i in range(135):
        x=rng.choice([-1,1])*rng.uniform(.53,1.05)
        z=rng.uniform(9.43,15.87)
        pos=A([x,.004,z])
        R=rot(0,rng.uniform(0,359))
        b.grid(pos+A([[[-.016,0,0],[0,.004,.022]],[[.004,.003,-.012],[.023,0,.006]]])@R.T,rose if i%3 else ivory,"silk")
    for s in [-1,1]:
        urn(b,A([s*1.1,0,16.69]),.37)
        spray(b,A([s*1.1,.74,16.69]),.25,947+s)
    # Garden rows, cane and ivory with ribbons.
    for s in [-1, 1]:
        for z in [10.66, 11.66, 12.66, 13.66, 14.66]:
            for i in range(-1 if s==1 and z==14.66 else 0,4):
                p = A([s * (1.45 + i * 0.637), 0, z])
                chair(b,p,i)
    # Table, velvet runner, signing pages, folded programmes.
    p = A([2.745, 0, 9.093])
    box(b, p + [0, 0.443, 0], [0.682, 0.445, 0.328], ivory, "silk", 23)
    box(b, p + [0, 0.892, 0], [0.424, 0.006, 0.331], [0.16, 0.376, 0.283], "twill")
    box(b, p + [0, 0.908, 0], [0.302, 0.014, 0.174], oak)
    panel(b, p + [0, 0.925, 0], 0.287, 0.164, rot(-90), "register", m=10)
    for i in range(8):
        box(
            b,
            p + [-0.46, 0.899 + i * 0.004, 0],
            [0.083, 0.002, 0.161],
            ivory if i % 2 else brass,
            R=rot(0, i * 3),
        )
    urn(b, p + [0.506, 0.89, 0], 0.129)
    base = A([-1.27, 0, 2.19])
    for s in [-1, 1]:
        tube(b, [base + [s * 0.376, 0, 0], base + [0, 1.81, 0]], 0.028, oak, res=6)
    box(b, base + [0, 1.1, 0], [0.484, 0.646, 0.027], oak, "wood")
    panel(b, base + [0, 1.1, -0.031], 0.479, 0.642, rot(0, 180), "welcome", m=10)
    spray(b, base + [0, 1.724, 0], 0.276, 31)
    rng = np.random.default_rng(436)
    for j in range(60):
        x = rng.uniform(-15, 15)
        z = rng.choice([-1, 1]) * rng.uniform(18, 24) + 6
        h = rng.uniform(1.46, 5.9)
        tube(b, [[x, -0.2, z], [x + 0.3, h, z]], 0.136, oak, "wood", res=6)
        for i in range(6):
            c = A([x, h, z]) + rng.uniform(-1, 1, 3)
            ball(b, c, [1.21, 1.06, 1.18], leaves * rng.uniform(0.48, 1.21), "stone", 5, res=6)
            panel(b, c + [0, 0.39, -np.sign(z) * 0.81], 1.4, 1.35, rot(0, i * 47, i * 52), "sprig", m=27)
    for s in [-1, 1]:
        for z in np.arange(-6, 17, 0.7):
            p = A([s * 4.07, 0.658, z])
            panel(b, p, 0.81, 0.844, rot(0, -81 * s, 0), "sprig", m=27)
            panel(b, p, 0.563, 0.491, rot(0, -18 * s, 12), "sprig", m=27)
            blossom(b, p + [0, 0.395, 0], 0.124, rose if z < 7 else ivory, 2)
    return b

def chair(b,p,i):
    box(b, p + [0, 0.463, 0], [0.23, 0.037, 0.221], ivory, "twill")
    for x in (-0.207, 0.207):
        for dz in [-0.17, 0.17]:
            tube(
                b, [p + [x, 0, dz], p + [x, 1.015 if dz < 0 else 0.442, dz]], 0.022, brass, res=5
            )
    for y in [0.72, 0.969]:
        box(b, p + [0, y, -0.169], [0.219, 0.044, 0.03], brass)
    for x in (-0.058, 0.058):
        box(b, p + [x, 0.827, -0.167], [0.016, 0.136, 0.021], brass)
    box(b, p + [0, 0.721, -0.209], [0.229, 0.061, 0.014], ivory, "silk")
    if i == -1:
        # Corsage tied just below the rail of the attendant's chair.
        for j in [-1,0,1]:
            blossom(b,p+[j*.067,.89+.031*j,-.124],.046,rose if j else ivory,3+j)
        tube(b,[p+[.02,.87,-.135],p+[.087,.815,-.123],p+[.068,.667,-.106]],.011,rose,"silk",res=5)
    if i == 0:
        blossom(b, p + [0, 0.72, -0.247], 0.063, rose, i)
