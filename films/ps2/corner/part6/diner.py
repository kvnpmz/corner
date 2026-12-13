from wardrobe import *

cream = [1, 0.89, 0.69]
ivory = [0.968, 0.96, 0.88]
red = [0.73, 0.105, 0.088]
green = [0.079, 0.315, 0.303]
chrome = [0.72, 0.73, 0.72]
dark = [0.106, 0.073, 0.082]
wood = [0.43, 0.208, 0.126]
fontdir = "/usr/share/fonts/TTF/"


def font(size, k="SansCondensed-Bold"):
    return ImageFont.truetype(fontdir + "DejaVu" + k + ".ttf", size)


def turn(b, pos, levels, c, t="", m=0, res=24):
    a = np.linspace(-pi, pi, res + 1)
    q = A([np.stack([r * np.sin(a), 0 * a + y, r * np.cos(a)], 1) for y, r in levels]) + pos
    b.grid(q, c, t, m)


def panel(b, p, r, t, R=rot(), m=18, c=[1, 1, 1]):
    w, h = r
    q = A([[[-w, h, 0], [w, h, 0]], [[-w, -h, 0], [w, -h, 0]]]) @ R.T + p
    b.grid(q, c, t, m, n=np.broadcast_to(R[:, 2], q.shape))


def cylinder(b, p, r, h, c, t="", m=0, n=16):
    turn(b, p, [(0, r), (0.94 * h, r), (h, r * 0.96), (h, 0)], c, t, m, n)


def paint():
    rng = np.random.default_rng(456)
    for k, name in [
        ("plank", "weathered_plank_siding"),
        ("plaster", "white_stucco"),
        ("stone", "brushed_concrete"),
    ]:
        register(k, Image.open(f"media/part5/textures/{name}.jpg").resize((768, 768)))
    y, x = np.mgrid[0:512, 0:512] / 512
    a = rng.standard_normal(x.shape)
    for key, pattern, col in [
        (
            "formica",
            0.86
            + 0.062 * a
            - 0.28 * (a > 1.84)
            + 0.045 * np.sin(x * 48 + np.sin(y * 22) + np.sin(98 * y + x * 55)),
            [239, 192, 140],
        ),
        (
            "pore",
            0.912
            + 0.09 * a
            + 0.11 * gaussian_filter(a, 4) * 9
            - 0.28 * (a > 1.69)
            + 0.126 * np.sin(30 * x + np.cos(45 * y)),
            [255, 172, 81],
        ),
        (
            "cloth",
            0.83 + 0.071 * a - 0.23 * np.exp(-(((x - 0.5) / 0.033) ** 2)) + 0.14 * np.cos(6.28 * x),
            [255, 250, 245],
        ),
        (
            "linoleum",
            np.where((x > 0.5) == (y > 0.5), 0.887, 0.18)
            + 0.035 * a
            - 0.12 * ((x % 0.5 < 0.008) | (y % 0.5 < 0.008)),
            [241, 229, 211],
        ),
        ("backsplash", 0.765 + 0.03 * a - 0.18 * ((x % 0.25 < 0.014) | (y % 0.25 < 0.014)), [184, 225, 207]),
    ]:
        register(key, Image.fromarray(np.clip(pattern[:, :, None] * col, 0, 255).astype("uint8")))
    im = Image.new("RGB", (768, 430), "#162f2d")
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 756, 418), outline="#eabcd5", width=3)
    d.text((384, 69), "SUNNY SIDE", anchor="mm", font=font(78, "Serif-Bold"), fill="#ffbc61")
    d.line((32, 126, 734, 126), width=5, fill="#d79665")
    for j, l in enumerate(["BUTTERMILK STACK", "EGGS & GRITS", "BLUE PLATE SPECIAL", "PIE OF THE DAY"]):
        d.text((42, 149 + j * 63), l, font=font(40), fill="#ffeed0")
        d.text(
            (705, 149 + j * 63),
            ["4.95", "3.25", "6.50", "2.10"][j],
            anchor="ra",
            font=font(40),
            fill="#ffc87f",
        )
    register("menu", im)
    for key, title, clr, fg in [
        ("soda", "Real Cola", "#ad2b1f", "#ffe7bc"),
        ("open", "OPEN  24 HRS", "#124347", "#ffb735"),
        ("jug", "MAPLE", "#852818", "#ffdd93"),
    ]:
        im = Image.new("RGB", (640, 250), clr)
        d = ImageDraw.Draw(im)
        d.rectangle((11, 11, 628, 238), outline=fg, width=5)
        d.text(
            (320, 125),
            title,
            font=font(
                84 if key == "open" else 109,
                "SerifCondensed-BoldItalic" if key == "soda" else "SansCondensed-Bold",
            ),
            anchor="mm",
            fill=fg,
        )
        register(key, im)


def seat(b, x=0, z=-0.24):
    box(b, [x, 0.23, z + 0.24], [0.717, 0.19, 0.241], wood, "plank", 19)
    box(b, [x, 0.399, z + 0.247], [0.743, 0.062, 0.262], red, "twill")
    box(b, [x, 0.751, z], [0.728, 0.323, 0.046], red, "twill")
    a = np.linspace(-pi, pi, 17)
    for i in range(-6, 7):
        xx = x + i * 0.108
        q = A(
            [
                np.stack(
                    [
                        xx + 0.056 * np.sign(np.sin(a)) * abs(np.sin(a)) ** 0.62 * r,
                        0 * a + y,
                        z + 0.062 * np.cos(a) * r + 0.014,
                    ],
                    1,
                )
                for y, r in [
                    (0.456, 0.8),
                    (0.47, 0.96),
                    (0.515, 1),
                    (0.973, 1),
                    (1.037, 0.92),
                    (1.069, 0.721),
                    (1.081, 0),
                ]
            ]
        )
        b.grid(q, red, "cloth", 23)
    for y in [0.47, 1.066, 1.083]:
        tube(
            b,
            [[x - 0.735, y, z + 0.05], [x + 0.735, y, z + 0.05]],
            0.009,
            cream if y != 1.083 else chrome,
            m=22,
        )
    for side in (-1, 1):
        box(b, [x + side * 0.716, 0.746, z], [0.02, 0.358, 0.071], chrome, m=22)


def mug(b, x, z, y=0.76):
    p = A([x, y, z])
    turn(
        b,
        p,
        [(0, 0.032), (0.009, 0.041), (0.087, 0.046), (0.091, 0.043), (0.09, 0.039), (0.077, 0.038)],
        ivory,
    )
    turn(b, p, [(0.078, 0.039), (0.079, 0)], [0.144, 0.058, 0.025])
    for v in [0.014, 0.019, 0.073]:
        turn(b, p, [(v, 0.044), (0.003 + v, 0.0445)], green)
    a = np.linspace(-1.75, 1.75, 14)
    tube(b, p + np.stack([0.043 + 0.025 * np.cos(a), 0.046 + 0.027 * np.sin(a), a * 0], 1), 0.0068, ivory)


def bottle(b, x, z, c, y=0.76):
    turn(
        b,
        [x, y, z],
        [(0, 0.027), (0.012, 0.032), (0.119, 0.03), (0.135, 0.017), (0.14, 0.017)],
        c,
        "twill",
        0,
        14,
    )
    turn(b, [x, y, z], [(0.132, 0.019), (0.147, 0.018), (0.172, 0.005), (0.173, 0)], cream)


def jug(b, x, z):
    p = A([x, 0.76, z])
    turn(b, p, [(0, 0.038), (0.016, 0.049), (0.097, 0.044), (0.132, 0.031)], [0.43, 0.167, 0.034], "", 7)
    turn(b, p, [(0.115, 0.039), (0.142, 0.044), (0.149, 0.032), (0.149, 0)], chrome, "", 22)
    tube(
        b,
        [p + [dx, dy, 0] for dx, dy in [(0.03, 0.118), (0.064, 0.105), (0.072, 0.06), (0.04, 0.038)]],
        0.009,
        dark,
    )
    panel(b, p + [0, 0.07, 0.048], [0.035, 0.018], "jug")


def room():
    paint()
    b = Batch()
    seat(b)
    box(b, [0, -0.06, 0], [8, 0.06, 7], ivory, "linoleum", 19, scale=21)
    box(b, [0, 3.1, -1], [7, 0.11, 5], cream, "plaster", 19, scale=5)
    box(b, [0, 1.47, -3.94], [6, 1.51, 0.06], cream, "plaster", 19, scale=5)
    box(b, [0, 1.014, -3.86], [5, 0.63, 0.025], ivory, "backsplash", 18, scale=[9, 2])
    box(b, [0, 2.48, -3.7], [5, 0.26, 0.24], green, "twill", 19)
    for y in [2.24, 2.285, 2.71]:
        box(b, [0, y, -3.443], [5, 0.018, 0.029], cream, m=7)
    for x in [0, 3.1, -3.1]:
        box(b, [x, 1.981, -3.32], [0.932, 0.529, 0.099], wood, "plank", 19)
        panel(b, [x, 1.981, -3.217], [0.9, 0.506], "menu")
    for x in [-1.56, 1.56]:
        box(b, [x, 1.81, -3.47], [0.514, 0.29, 0.07], dark)
        panel(b, [x, 1.81, -3.39], [0.493, 0.26], "soda")
        box(b, [x, 1.13, -3.46], [0.42, 0.24, 0.248], chrome, "stone", 19)
        for k in range(3):
            cylinder(b, [x - 0.25 + 0.25 * k, 1.385, -3.39], 0.088, 0.21, dark)
            cylinder(b, [x - 0.25 + 0.25 * k, 1.57, -3.39], 0.093, 0.025, chrome, m=22)
    box(b, [0, 0.45, -2.06], [4, 0.45, 0.27], green, "twill", 19)
    box(b, [0, 0.935, -2.05], [4, 0.055, 0.334], cream, "formica", 18, scale=5)
    for y in [0.84, 0.89, 0.953]:
        tube(b, [[-4, y, -1.713], [4, y, -1.713]], 0.016, chrome, m=22)
    for i in range(-5, 6):
        x = i * 0.694
        cylinder(b, [x, 0, -1.361], 0.15, 0.044, chrome, m=22)
        cylinder(b, [x, 0.03, -1.361], 0.047, 0.596, chrome, m=22)
        cylinder(b, [x, 0.58, -1.361], 0.176, 0.057, chrome, m=22)
        cylinder(b, [x, 0.635, -1.361], 0.181, 0.084, red, "twill")
        mug(b, x, -1.89, 0.99)
        if not i % 2:
            bottle(b, x + 0.15, -1.97, red, 0.99)
            bottle(b, x + 0.24, -1.97, [0.98, 0.66, 0.076], 0.99)
            box(b, [x - 0.24, 1.067, -1.956], [0.078, 0.078, 0.055], chrome, m=22)
            box(b, [x - 0.24, 1.097, -1.896], [0.059, 0.022, 0.006], ivory)
    for i in range(-3, 4):
        x = i * 1.218 + 0.585
        cylinder(b, [x, 1.993, -1.875], 0.011, 1.1, dark)
        turn(
            b,
            [x, 2, -1.875],
            [(-0.093, 0.228), (-0.06, 0.221), (0.071, 0.088), (0.117, 0.065), (0.122, 0)],
            [0.97, 0.307, 0.098],
            "",
            6,
        )
        cylinder(b, [x, 1.891, -1.875], 0.226, 0.022, [1, 0.87, 0.51], m=6)
        ball(b, [x, 1.89, -1.875], [0.132, 0.059, 0.132], [1, 0.939, 0.641], m=6)
    for s in [-1, 1]:
        X = s * 2.41
        box(b, [X, 0.429, -1], [0.083, 0.429, 4], wood, "plank", 19, scale=4)
        for y in [0.862, 2.4, 2.74]:
            box(b, [X, y, -1], [0.103, 0.041, 4], cream, m=19)
        for z in np.arange(-3.7, 3.41, 1.376):
            box(b, [X, 1.821, z], [0.068, 1.15, 0.045], green, m=19)
        for y in np.arange(2.05, 2.94, 0.082):
            box(b, [X, y, -1], [0.09, 0.018, 4], wood, "plank", 19)
        panel(b, [X - s * 0.105, 1.727, -1.113], [0.412, 0.15], "open", rot(0, -s * 90))
        for i, z in enumerate(np.arange(-9.0, 6.0, 2.1)):
            h = 2.26 + 0.581 * sin(i * 4)
            box(
                b,
                [s * 7, h / 2, z],
                [0.88, h / 2, 1.05],
                [0.971, 0.753, 0.56] if i % 2 else [0.637, 0.789, 0.78],
                "plaster",
                18,
            )
            for j in [-0.5, 0.5]:
                box(b, [s * 6.09, 1.3, z + j], [0.04, 0.58, 0.354], [0.23, 0.316, 0.39], m=18)
            box(b, [s * 6.101, h, z], [0.12, 0.061, 1.05], cream, m=18)
        box(b, [s * 4.211, -0.17, -1], [1.77, 0.17, 10], [0.456, 0.451, 0.472], "stone", 18)
    box(b, [0, 2, 0], [20, 11, 20], cream, m=8)
    return b


def table():
    b = Batch()
    box(b, [0, 0.728, 0.585], [0.74, 0.032, 0.386], cream, "formica", 25, scale=[1.7, 1])
    for yy in [0.711, 0.745]:
        tube(b, [[-0.748, yy, 0.97], [0.748, yy, 0.97]], 0.013, chrome, m=22)
    for x in [-0.626, 0.626]:
        cylinder(b, [x, 0, 0.595], 0.041, 0.707, chrome, m=22)
    mug(b, -0.492, 0.484)
    mug(b, 0.433, 0.514)
    jug(b, 0.278, 0.591)
    bottle(b, -0.61, 0.68, red)
    bottle(b, -0.525, 0.683, [0.998, 0.634, 0.044])
    for x in [-0.43, -0.363]:
        cylinder(b, [x, 0.76, 0.723], 0.024, 0.078, ivory if x < -0.417 else dark)
        cylinder(b, [x, 0.838, 0.723], 0.024, 0.023, chrome, m=22)
    breakfast(b)
    return b


def faceplate(f, live):
    im = Image.new("RGB", (512, 232), "#0b2025")
    d = ImageDraw.Draw(im)
    for i in range(5):
        d.rectangle((21 + i * 10, 34 - 5 * i, 27 + i * 10, 38), fill="#e8eee1")
    d.rectangle((444, 15, 488, 34), outline="#b2e6dc", width=2)
    d.rectangle((488, 21, 493, 29), fill="#91bbc9")
    d.rectangle((449, 19, 460, 30), fill="#ff6554")
    d.text((255, 24), "S P E A K E R", font=font(20), anchor="mm", fill="#88ecb2")
    d.text((253, 91), "DESTINY", font=font(66), anchor="mm", fill="#fff3db")
    d.text((257, 161), "%02d:%02d" % divmod(f // 30 + 96, 60), font=font(45), fill="white", anchor="mm")
    d.rounded_rectangle((432, 146, 500, 204), 25, fill="#ec3538")
    d.arc((448, 166, 484, 198), 194, 344, fill="white", width=9)
    for i in range(11):
        h = 3 + int(live * (10 + 16 * abs(sin(2 * i + f * 0.615))))
        d.rectangle((25 + i * 12, 171 - h, 30 + i * 12, 171 + h), fill="#85fbbc")
    if "phone" in textures:
        textures["phone"].release()
    register("phone", im)


def stack():
    b = Batch()
    turn(
        b,
        [0, 0, 0],
        [
            (0.001, 0.068),
            (0.004, 0.096),
            (0.017, 0.133),
            (0.023, 0.134),
            (0.026, 0.129),
            (0.012, 0.09),
            (0.011, 0),
        ],
        ivory,
    )
    for h in [0.024, 0.0255]:
        turn(b, [0, 0, 0], [(h, 0.131), (h + 0.0005, 0.128)], green)
    for i in range(4):
        p = [0.003 * sin(i * 4), 0.011 + i * 0.016, 0.002 * cos(i * 4)]
        turn(
            b,
            p,
            [(0, 0.09), (0.002, 0.099), (0.009, 0.102), (0.013, 0.101), (0.016, 0.095)],
            [1, 0.854, 0.589],
            "pore",
            0,
            32,
        )
        panel(b, A(p) + [0, 0.0162, 0], [0.096, 0.096], "cake", rot(-90), 25)
    for a in [-1.38, -0.88, 0.19, 0.68, 1.71, 2.74]:
        x, z = 0.101 * sin(a), 0.101 * cos(a)
        length = 0.058 if a < 0 or a == 0.68 else 0.038
        syrup = [0.611, 0.284, 0.077]
        tube(
            b,
            [
                [x * 0.813, 0.074, z * 0.786],
                [x * 0.96, 0.075, z * 0.96],
                [x, 0.071, z],
                [x, 0.059, z],
                [x, 0.075 - length, z],
            ],
            [0.004, 0.005, 0.004, 0.004, 0.003],
            syrup,
            m=21,
        )
        ball(b, [x, 0.075 - length, z], 0.0047, syrup, m=21)
        if length > 0.05:
            ball(b, [x, 0.018, z], [0.013, 0.002, 0.018], syrup, m=21)
    ball(b, [0.033, 0.075, -0.058], [0.033, 0.002, 0.021], [1, 0.727, 0.219], m=21)
    box(b, [0.037, 0.082, -0.058], [0.021, 0.007, 0.016], [1, 0.86, 0.447], R=rot(0, 18, -2))
    R = rot(0, -7)
    for v, r, c in [
        (0.077, 0.007, [0.046, 0.033, 0.034]),
        (0.082, 0.007, dark),
        (0.084, 0.0072, chrome),
        (0.087, 0.007, dark),
    ]:
        x, z = 0.083 - r, 0.041 - r
        box(b, [0, v, 0.008], [x + r, 0.00195, z], c, R=R)
        box(b, [0, v, 0.008], [x, 0.00194, z + r], c, R=R)
        for i in (-1, 1):
            for j in (-1, 1):
                cylinder(b, A([0, v - 0.0019, 0.008]) + R @ [x * i, 0, z * j], r, 0.0038, c)
    box(b, A([0, 0.082, 0.008]) + R @ [0.037, 0, 0.042], [0.009, 0.0016, 0.001], chrome, m=22, R=R)
    panel(b, [0, 0.0891, 0.008], [0.077, 0.036], "phone", R @ rot(-90), 6)
    return b


def plated():
    im = Image.new("RGBA", (512, 512))
    y, x = np.mgrid[-256:256, -256:256]
    a = np.asarray(im).copy()
    v = np.hypot(x, y) / 256
    rng = np.random.default_rng(268)
    n = rng.normal(size=v.shape)
    a[:, :, :3] = np.clip(
        (0.77 + 0.061 * n + 0.176 * gaussian_filter(n, 9) * 17 + 0.39 * v**10 - 0.25 * (n > 1.48))[:, :, None]
        * [224, 139, 57],
        0,
        255,
    )
    mask = (v < 0.946 + 0.05 * np.sin(np.arctan2(x, y) * 8)) & (
        v > 0.734 + 0.136 * np.cos(np.arctan2(x, y) * 7)
    )
    a[mask, :3] = (a[mask, :3] * [0.692, 0.57, 0.46]).astype("uint8")
    a[:, :, 3] = (v < 1) * 255
    register("cake", Image.fromarray(a))
    return stack()


def breakfast(b):
    rng = np.random.default_rng(116)
    im = Image.new("RGB", (512, 352), "#ecdbb0")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, 498, 340), 18, outline="#b14e2f", width=5)
    d.text((256, 63), "SUNNY SIDE", anchor="mm", font=font(54, "Serif-Bold"), fill="#953922")
    for i, l in enumerate(
        [
            "•   BREAKFAST ALL DAY   •",
            "Coffee   /   1.25       Toast   /   1.50",
            "Bottomless cup until eleven",
            "~  COME AGAIN  ~",
        ]
    ):
        d.text((256, 132 + i * 56), l, font=font(23), anchor="mm", fill="#413535")
    register("placemat", im)
    panel(b, [0.255, 0.761, 0.617], [0.207, 0.152], "placemat", rot(-90, 8), 24)
    mug(b, 0.059, 0.595, 0.762)
    panel(b, [-0.199, 0.761, 0.741], [0.188, 0.132], "placemat", rot(-90, -7), 24)
    turn(
        b,
        [-0.161, 0.762, 0.721],
        [(0, 0.078), (0.024, 0.155), (0.029, 0.153), (0.014, 0.113), (0.013, 0)],
        ivory,
    )
    for j in range(2):
        x = -0.222 + 0.116 * j
        for a in range(7):
            ball(
                b,
                [x + 0.028 * cos(a), 0.781, 0.702 + 0.032 * sin(a)],
                [0.036, 0.007, 0.03],
                [1, 0.93, 0.785],
                "twill",
            )
        ball(b, [x, 0.788, 0.704], [0.032, 0.019, 0.033], [1, 0.595, 0.089], m=25)
    for j in range(2):
        a = np.linspace(-0.089, 0.089, 21)
        q = np.stack(
            [
                np.stack(
                    [
                        a - 0.15,
                        0.791 + 0.005 * np.sin(a * 131 + j) + 0.003 * np.sin(a * 173 - j),
                        a * 0.154 + 0.772 + 0.026 * j + c,
                    ],
                    1,
                )
                for c in [-0.013, -0.008, 0.004, 0.008, 0.013]
            ]
        )
        for i in range(4):
            b.grid(
                q[i : i + 2],
                [[0.48, 0.166, 0.099], [0.941, 0.653, 0.45], [0.64, 0.188, 0.086], [0.455, 0.127, 0.069]][i],
                "twill",
                flip=True,
            )
    for j in range(2):
        R = rot(0, -11 + j * 19, 0)
        box(b, [-0.304, 0.798 + 0.023 * j, 0.604], [0.055, 0.011, 0.044], [0.431, 0.163, 0.043], "pore", R=R)
        box(b, [-0.304, 0.809 + 0.023 * j, 0.604], [0.051, 0.001, 0.04], [1, 0.864, 0.647], "pore", R=R)
    for j in range(50):
        x, z = rng.uniform(-0.42, 0.36), rng.uniform(0.55, 0.864)
        ball(b, [x, 0.762, z], rng.uniform(0.0008, 0.0028), [0.58, 0.282, 0.115], res=5)
