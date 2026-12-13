from tailor import *
from district import panel, sign
from motion import *


def font(n, serif=False):
    return ImageFont.truetype(
        "/usr/share/fonts/TTF/DejaVu" + ("Serif" if serif else "SansCondensed") + "-Bold.ttf", n
    )


def label(name, rows, bg="#1c3839", fg="#ffdea1"):
    im = Image.new("RGB", (768, 512), bg)
    d = ImageDraw.Draw(im)
    for w in [11, 19]:
        d.rectangle((w, w, 767 - w, 511 - w), outline=fg, width=4 if w == 11 else 1)
    for text, y, size, serif in rows:
        d.text((384, y), text, font=font(size, serif), fill=fg, anchor="mm")
    register(name, im)


def phone(b, P, R, f, top, mid, bottom, live=0, enabled=True):
    im = Image.new("RGB", (620, 296), "#0d2830")
    d = ImageDraw.Draw(im)
    ink = "#ffdb83" if "ALARM" in top else "#78e8cb"
    for i in range(5):
        d.rectangle((24 + 10 * i, 43 - i * 6, 29 + 10 * i, 47), fill=ink)
    d.rectangle((542, 19, 592, 42), outline=ink, width=3)
    d.rectangle((547, 24, 568, 37), fill=ink)
    for txt, y, n, col in [(top, 44, 40, ink), (mid, 137, 100, "#fff8e4"), (bottom, 238, 47, ink)]:
        d.text((310, y), txt, font=font(n), anchor="mm", fill=col)
    if "ALARM" in top or "CALL" in bottom:
        d.rounded_rectangle((483, 203, 589, 267), 31, "#4aa56d" if enabled else "#717777")
        x = 555 if enabled else 516
        d.ellipse((x - 24, 211, x + 24, 259), "ivory")
    else:
        if mid in ("DESTINY", "GUS"):
            d.ellipse((515, 200, 585, 270), fill="#30b87e" if top == "INCOMING" else "#ed4735")
            d.arc((525, 225, 575, 256), 190, 350, fill="white", width=9)
        for i in range(10):
            h = 3 + int((live + 0.09) * abs(sin(2 * i + f * 0.62)) * 29)
            d.rectangle((31 + 11 * i, 233 - h, 36 + 11 * i, 233 + h), fill=ink)
    if top == "OFF":
        im.paste("#151421", (0, 0, 620, 296))
    if bottom == "Ended":
        d.rectangle((5, 180, 615, 295), fill="#0d2830")
        d.text((310, 232), "Call ended", font=font(52), fill="#ffcc91", anchor="mm")
    if "phone" in textures:
        textures["phone"].release()
    register("phone", im)

    def tr(x):
        return A(x) @ R.T + P

    for z, c in [(-0.005, [0.047, 0.029, 0.043]), (0, [0.47, 0.467, 0.43]), (0.0036, [0.06, 0.04, 0.056])]:
        box(b, tr([0, 0, z]), [0.086, 0.039, 0.0024], c, R=R)
        box(b, tr([0, 0, z]), [0.081, 0.044, 0.0023], c, R=R)
        for sx in (-1, 1):
            for sy in (-1, 1):
                tube(b, [tr([0.081 * sx, 0.039 * sy, z + i]) for i in [-0.0024, 0.0024]], 0.005, c, res=9)
    # Rear camera, metal ring and flash, visible when the handset is at his ear.
    for radius, z, col in [
        (0.011, -0.007, [0.45, 0.46, 0.51]),
        (0.008, -0.009, [0.036, 0.04, 0.07]),
        (0.004, -0.010, [0.15, 0.222, 0.37]),
    ]:
        ball(b, tr([0.064, 0.021, z]), [radius, radius, 0.003], col, R=R, res=8)
    ball(b, tr([0.041, 0.021, -0.007]), 0.0045, [0.96, 0.81, 0.59], res=6)
    panel(b, tr([0, 0, 0.0061]), 0.081, 0.039, R, "phone", m=6)
    box(b, tr([0.039, -0.044, 0]), [0.012, 0.001, 0.0015], [0.56, 0.477, 0.35], m=7, R=R)


def paintroom():
    for name, file in [("oak", "weathered_plank_siding"), ("plaster", "white_stucco")]:
        im = Image.open("media/part5/textures/" + file + ".jpg").convert("RGB")
        register(name, im.resize((1024, 1024)))
    label(
        "tailors",
        [("E S T.    1 9 5 6", 91, 38, 0), ("FELIX", 230, 169, 1), ("F I N E   M E N S W E A R", 391, 40, 0)],
    )
    label(
        "service",
        [
            ("PERSONALISE", 94, 75, 0),
            ("your tie", 210, 110, 1),
            ("Gold lettering", 344, 64, 1),
            ("WHILE YOU WAIT", 428, 48, 0),
        ],
        "#4f1f29",
    )
    label("tag", [("F E L I X", 138, 83, 1), ("M • 40", 342, 128, 0)], "#e4d0ad", "#493329")
    label("initial", [("A", 260, 315, 1)], "#312639")
    label("clock", [("DAY", 122, 94, 0), ("OFF", 329, 164, 1)])
    for key, time in (
        ("eight", "8:00"),
        ("nine", "9:00"),
        ("ten", "10:00"),
        ("eleven", "11:00"),
        ("almost", "11:59"),
        ("twelve", "12:00"),
    ):
        im = Image.new("RGB", (512, 216), "#10151e")
        d = ImageDraw.Draw(im)
        d.text((218, 106), time, "#fff486", font=font(139), anchor="mm")
        d.text((460, 148), "PM" if key == "twelve" else "AM", "#ffda81", font=font(49), anchor="mm")
        register(key, im)
    # Cherry with brushed grain
    rng = np.random.default_rng(715)
    v, u = np.mgrid[:512, :512]
    i = u + 0.27 * v + 8 * np.sin(0.013 * v + 0.03 * u) + 5 * np.cos(0.042 * u + 0.008 * v)
    sc = (
        0.84
        + 0.05 * np.cos(i * 0.48)
        + 0.042 * np.sin(i * 1.15)
        + 0.071 * np.sin(0.11 * i)
        + 0.027 * rng.normal(size=i.shape)
    )
    register("cherry", Image.fromarray(np.uint8(np.clip(sc[:, :, None] * [182, 98, 54], 0, 255))))


def bedroom():
    b = Batch()
    box(b, [0, 0.575, 0.53], [0.76, 0.105, 1.16], [0.278, 0.472, 0.477], "tee", scale=3)
    box(b, [0, 1.043, -0.513], [1.88, 0.71, 0.064], [0.62, 0.333, 0.239], "oak", scale=2)
    box(b, [0.449, 0.679, 0.005], [0.244, 0.049, 0.29], [0.86, 0.635, 0.438], "oak")
    box(b, [0.449, 0.589, 0.005], [0.213, 0.09, 0.27], [0.65, 0.394, 0.244], "oak")
    # Far wall and ceiling from his view up past the receiver.
    box(b, [0, 1.81, 2.53], [4.6, 2.65, 0.05], [0.55, 0.65, 0.599], "tee", scale=3.5)
    box(b, [0, 2.673, 1.21], [4.6, 0.05, 2.8], [0.812, 0.768, 0.652], "tee", scale=3)
    box(b, [0, 2.57, 2.459], [4.6, 0.05, 0.036], [0.58, 0.407, 0.287], "oak", scale=4)
    for x in [-1.8, -0.6, 0.6, 1.8]:
        box(b, [x, 2.582, 1.27], [0.036, 0.046, 1.22], [0.67, 0.425, 0.317], "oak", scale=5)
    # Painted plaster behind the headboard and a rubbed oak top rail.
    box(b, [0, 1.95, -0.627], [4.6, 2.65, 0.046], [0.506, 0.63, 0.608], "tee", scale=4)
    box(b, [0, 1.75, -0.49], [1.89, 0.026, 0.072], [0.78, 0.504, 0.317], "oak", scale=3)
    box(b, [0, 1.68, -0.452], [1.88, 0.012, 0.018], [0.59, 0.394, 0.261], "oak", scale=3)
    for x in [-1.02, -0.52, 0, 0.52, 1.02]:
        box(b, [x, 1.36, -0.452], [0.011, 0.298, 0.008], [0.68, 0.411, 0.31], "oak", scale=3)
    # Folded edge of a quilt over the legs. Keep the hip covered at full extension.
    ball(b, [-0.038, 0.783, 0.558], [0.17, 0.122, 0.182], [0.191, 0.258, 0.329], "twill", res=18)
    for x in [-0.128, 0.05]:
        ball(b, [x, 0.777, 1.01], [0.095, 0.121, 0.492], [0.191, 0.258, 0.329], "twill", res=16)
    x = np.linspace(-0.544, 0.22, 45)
    folds = 0.008 * np.cos(x * 56) + 0.013 * np.sin(x * 29)
    q = []
    for z, r in [
        (0.529, 0.50),
        (0.507, 0.864),
        (0.49, 0.989),
        (0.516, 1.04),
        (0.577, 1),
        (0.62, 0.94),
        (0.73, 1),
        (0.93, 0.94),
        (1.67, 0.74),
    ]:
        y = 0.675 + r * (0.268 * np.exp(-(((x + 0.044) / 0.249) ** 4)) + folds)
        q.append(np.stack((x, y, z + 0.021 * np.sin(x * 18)), 1))
    b.grid(A(q), [0.387, 0.613, 0.616], "tee", flip=True)
    tube(b, q[2], 0.005, [0.88, 0.844, 0.66], "tee", axis=[0, 0, 1], res=6)
    # reeded lamp foot, paperback, water
    for r, h in [(0.099, 0.014), (0.067, 0.02), (0.03, 0.056), (0.017, 0.16)]:
        tube(b, [[0.505, 0.726, -0.158], [0.505, 0.73 + h, -0.158]], [r, 0.85 * r], gold, "twill", 7, res=18)
        ball(b, [0.505, 0.73 + h, -0.158], [r, 0.008, r], gold, m=7)
    for j, c in enumerate(([0.53, 0.12, 0.11], [0.924, 0.758, 0.504], [0.58, 0.11, 0.127])):
        box(b, [0.528, 0.736 + j * 0.014, 0.169], [0.089, 0.008, 0.109], c, "twill", R=rot(0, -8))
    tube(b, [[0.535, 0.778, 0.158], [0.535, 0.858, 0.158]], [0.03, 0.037], [0.21, 0.42, 0.487], m=21, res=19)
    ball(b, [0.535, 0.851, 0.158], [0.035, 0.006, 0.035], [0.164, 0.076, 0.062], res=16)
    a = np.linspace(0, 2 * pi, 47)
    q = []
    for h, r in [
        (-0.044, 0),
        (-0.031, 0.94),
        (0.004, 1),
        (0.024, 0.91),
        (0.052, 0.75),
        (0.069, 0.45),
        (0.058, 0.32),
        (0.038, 0.21),
        (0.035, 0),
    ]:
        x = 0.258 * r * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.57
        z = 0.207 * r * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.57
        q.append(np.stack([x, 0.72 + h + 0.008 * np.sin(a * 12) * r, z], 1) + [-0.042, 0, -0.054])
    b.grid(A(q), [0.982, 0.89, 0.733], "tee")
    tube(b, q[2], 0.003, [0.534, 0.321, 0.253], axis=[0, 1, 0], res=6)
    return b


def curtain(b, close):
    for side in [-1, 1]:
        v, u = np.mgrid[0:1:20j, 0:1:91j]
        x = 0.901 - u * (0.24 + 0.664 * close)
        z = 0.046 * np.sin(14 * pi * u) + 0.018 * np.sin(5 * pi * u + 3 * v)
        y = 2.074 - 2.03 * v + 0.025 * np.sin(u * 12) * v
        q = np.stack([x * side, y, z], 2) + [0, 0, -1.295]
        b.grid(q, [0.551, 0.186, 0.176], "twill", flip=side < 0)
        tube(b, q[:, -1], 0.008, gold, "twill", res=7)
        tube(b, q[1], 0.006, gold, res=6, axis=[0, 1, 0])
        for p in q[0, ::10]:
            a = np.linspace(0, 2 * pi, 13)
            tube(
                b,
                np.stack([a * 0, 0.063 * np.cos(a), 0.063 * np.sin(a)], 1) + p + [0, 0.044, 0],
                0.006,
                gold,
                m=7,
                axis=[1, 0, 0],
                res=6,
            )


def coat(b, P, R, c, t="check", front=True):
    def tr(x):
        return A(x) @ R.T + P

    # wooden hanger yoke; hook crown goes over the bar
    tube(
        b,
        tr(
            [
                [0, -0.137, 0],
                [0, -0.06, 0],
                [0.028, -0.03, 0],
                [0.021, -0.005, 0],
                [0, 0.002, 0],
                [-0.019, -0.006, 0],
                [-0.021, -0.029, 0],
            ]
        ),
        0.004,
        gold,
        m=7,
        axis=[0, 0, 1],
        res=6,
    )
    tube(
        b,
        tr([[-0.213, -0.206, 0], [0, -0.124, 0], [0.213, -0.206, 0]]),
        [0.016, 0.03, 0.016],
        [1] * 3,
        "cherry",
        axis=[0, 0, 1],
    )
    a = np.linspace(-pi, pi, 21)
    q = tr(
        [
            np.stack([rx * np.sin(a), a * 0 - y, rz * np.cos(a)], 1)
            for y, rx, rz in [
                (0.112, 0.065, 0.042),
                (0.137, 0.129, 0.063),
                (0.178, 0.235, 0.078),
                (0.235, 0.229, 0.082),
                (0.474, 0.172, 0.074),
                (0.76, 0.185, 0.087),
                (0.817, 0.187, 0.084),
            ]
        ]
    )
    b.grid(q, c, t, flip=True)
    for s in [-1, 1]:
        tube(
            b,
            tr(
                [
                    [0.17 * s, -0.153, 0],
                    [0.216 * s, -0.21, 0],
                    [0.215 * s, -0.412, 0],
                    [0.233 * s, -0.746, 0.018],
                ]
            ),
            [0.028, 0.062, 0.054, 0.043],
            c,
            t,
            res=9,
        )
        Q = tr(
            [
                [[s * x, -y, z], [s * r, -y, z - 0.012]]
                for x, y, r, z in [
                    (0.055, 0.116, 0.06, 0.057),
                    (0.051, 0.154, 0.137, 0.078),
                    (0.043, 0.18, 0.096, 0.086),
                    (0.04, 0.195, 0.144, 0.088),
                    (0.012, 0.383, 0.045, 0.089),
                    (0, 0.473, 0.008, 0.078),
                ]
            ]
        )
        b.grid(Q, A(c) * 1.38, "silk", flip=s == 1)
    if front:
        for y in [0.481, 0.56]:
            ball(b, tr([0, -y, 0.081]), 0.009, [0.134, 0.094, 0.076], m=7, res=8)
        panel(b, tr([0.111, -0.241, 0.095]), 0.036, 0.049, R @ rot(0, 0, -8), "tag", m=10)


def shoproom():
    b = Batch()
    cream = [1, 0.811, 0.533]
    wood = [0.961, 0.826, 0.724]
    dark = [0.27, 0.163, 0.13]
    box(b, [0, -0.046, 0], [3, 0.045, 3], [0.692, 0.395, 0.245], "oak", scale=4)
    box(b, [0, -0.005, 0], [1.4, 0.006, 1.25], [0.467, 0.211, 0.172], "check", scale=5)
    box(b, [0, 1.594, -2.091], [3.57, 1.594, 0.066], [0.77, 0.541, 0.345], "plaster", scale=4)
    box(b, [0, 2.764, 0], [4, 0.064, 3], cream, "plaster", scale=3)
    for s in [-1, 1]:
        x = s * 1.81
        box(b, [x, 1.38, -1.824], [0.84, 1.382, 0.075], wood, "cherry", scale=3)
        for dx in [-0.809, 0.789]:
            box(b, [x + dx, 1.36, -1.646], [0.047, 1.3, 0.19], dark, "oak")
        for y in [0.15, 0.64, 1.96, 2.31, 2.62]:
            box(b, [x, y, -1.57], [0.88, 0.034, 0.32], wood, "cherry")
            box(b, [x, y, -1.24], [0.88, 0.008, 0.007], gold, m=7)
        tube(b, [[x - 0.82, 1.799, -1.424], [x + 0.82, 1.799, -1.424]], 0.016, gold, m=7)
        for j in range(11):
            c = [
                [0.231, 0.222, 0.24],
                [0.56, 0.396, 0.294],
                [0.132, 0.27, 0.27],
                [0.23, 0.304, 0.445],
                [0.474, 0.22, 0.21],
            ][(j * 3 + s) % 5]
            coat(
                b,
                [x - 0.71 + 0.142 * j, 1.811, -1.425],
                rot(0, 55 * s),
                c,
                "check" if j % 2 else "stripe",
                False,
            )
            for y in [0.224, 2.046, 2.135, 2.414]:
                if j % 3 == 0:
                    box(b, [x - 0.595 + j * 0.131, y, -1.456], [0.172, 0.042, 0.141], A(c) * 1.42, "tee")
        for h in [0.05, 2.395, 2.45]:
            box(b, [0, h, -1.5], [1.012, 0.028, 0.102], wood, "cherry")
        box(b, [s * 0.949, 1.172, -1.51], [0.064, 1.191, 0.113], wood, "cherry")
        tube(b, [[s * 1.59, 2.69, -0.831], [s * 1.59, 2.24, -0.831]], 0.009, dark)
        tube(
            b,
            [[s * 1.59, 2.316, -0.831], [s * 1.59, 2.173, -0.831]],
            [0.052, 0.174],
            [0.246, 0.362, 0.294],
            "twill",
            res=18,
        )
        ball(b, [s * 1.59, 2.173, -0.831], [0.17, 0.022, 0.17], [1, 0.896, 0.598], m=10, res=18)
        for j in range(4):
            box(b, [s * 2.73, 1.32, j * 0.93 - 0.845], [0.065, 1.34, 0.042], wood, "cherry")
        box(b, [s * 2.79, 0.403, 0.229], [0.1, 0.404, 2.036], wood, "cherry")
        box(b, [s * 2.81, 1.867, 0], [0.03, 1.023, 2.17], [1, 0.913, 0.721], m=6)
    tube(b, [[-0.95, 2.135, -1.295], [0.95, 2.135, -1.295]], 0.018, gold, m=7)
    panel(b, [0, 2.353, -1.358], 0.444, 0.208, rot(), "tailors", m=10)
    # till and lettering service
    box(b, [-1.215, 0.518, 0.545], [0.64, 0.511, 0.61], wood, "cherry", scale=2)
    box(b, [-1.215, 1.025, 0.545], [0.672, 0.041, 0.64], [1.1] * 3, "cherry")
    box(b, [-1.153, 1.265, 0.763], [0.294, 0.204, 0.027], gold, m=7)
    panel(b, [-1.153, 1.265, 0.793], 0.284, 0.196, rot(), "service", m=10)
    for j, c in enumerate([silk, [0.161, 0.28, 0.342], [0.521, 0.189, 0.133]]):
        x = -0.774 + 0.079 * j
        box(b, [x, 1.221, 0.895], [0.038, 0.151, 0.028], c, "silk", R=rot(-9))
        box(b, [x, 1.352, 0.894], [0.04, 0.038, 0.043], c, "silk")
        panel(b, [x, 1.21, 0.933], 0.035, 0.057, rot(), "initial", m=10)
    # Rolled silk, brass thread spools and a yardstick on the glass
    for j, c in enumerate(([0.077, 0.154, 0.158], [0.456, 0.175, 0.122], [0.638, 0.405, 0.133])):
        center = A([-1.531, 1.071, 0.842 - j * 0.116])
        for y, r, color in [(0.016, 0.049, dark), (0.065, 0.039, c), (0.123, 0.049, dark)]:
            tube(b, [center + [0, y - 0.01, 0], center + [0, y + 0.01, 0]], r, color, "silk", res=14)
            ball(b, center + [0, y + 0.009, 0], [r, 0.006, r], color, "silk", res=14)
        tube(b, [center + [0, 0.025, 0], center + [0, 0.116, 0]], 0.038, c, "silk", res=14)
    box(b, [-1.16, 1.076, 1.112], [0.525, 0.008, 0.026], [0.995, 0.733, 0.39], "twill")
    for j in range(75):
        box(b, [-1.66 + j * 0.0134, 1.085, 1.126], [0.00093, 0.001, 0.018 if j % 5 == 0 else 0.008], dark)
    # Walnut valance, finials, light on fitted shirt boxes
    for s in [-1, 1]:
        box(b, [s * 1.813, 2.614, -1.286], [0.876, 0.055, 0.081], wood, "cherry")
        for j in range(4):
            x = s * (1.218 + 0.389 * j)
            for y in [2.046, 2.135, 2.414]:
                box(b, [x, y, -1.309], [0.027, 0.014, 0.003], cream, "twill")
                box(b, [x, y + 0.036, -1.315], [0.171, 0.004, 0.002], dark)
            box(b, [s * 2.695, 1.964, -1.1 + 0.96 * j], [0.036, 0.019, 0.485], dark)
        for y in [0.832, 0.946, 2.446]:
            box(b, [s * 2.705, y, 0.229], [0.037, 0.025, 2.036], wood, "cherry")
    # floor rail
    for z in [-0.784, 0.612]:
        tube(b, [[0.845, 0, z], [0.845, 1.506, z]], 0.016, gold, m=7)
        ball(b, [0.845, 0.024, z], [0.254, 0.03, 0.108], dark, res=10)
        ball(b, [0.845, 1.506, z], 0.03, gold, m=7)
    tube(b, [[0.845, 1.507, -0.78], [0.845, 1.507, 0.61]], 0.014, gold, m=7)
    for j in range(7):
        coat(
            b,
            [0.845, 1.531, -0.629 + 0.134 * j],
            rot(0, -57),
            [cloth["M"], [0.389, 0.274, 0.182], [0.176, 0.239, 0.312]][j % 3],
        )
    return b


def cradle(b, P, R, W, tap=0, release=0):
    # Fingers curl from beneath the case, thumb on the opposite short edge.
    def tr(p):
        return A(p) @ R.T + P

    clr = skin["M"]
    palm = tr([0.009, 0, -0.034])
    tube(b, [W, palm], [0.029, 0.033], clr, "hide")
    ball(b, palm, [0.048, 0.044, 0.026], clr, "hide", R=R)
    for i in range(4):
        x = 0.013 - i * 0.017
        path = tr(
            [
                [x, 0.004, -0.036],
                [x - 0.019, 0.019, -0.021],
                [x - 0.039, 0.038, -0.017],
                [x - 0.04, 0.051, -0.005],
                [x - 0.039, 0.047, 0.008],
            ]
        )
        if release:
            y = 0.029 - 0.019 * i
            tip = [0.098, 0.107, 0.101, 0.088][i]
            open_path = tr(
                [
                    [0.014, y * 0.7, -0.034],
                    [0.039, y, -0.034],
                    [tip * 0.65, y * 1.08, -0.029],
                    [tip * 0.87, y * 1.1, -0.019],
                    [tip, y * 1.12, -0.010],
                ]
            )
            path = path * (1 - release) + open_path * release
        tube(b, path, [0.013, 0.012, 0.01, 0.009, 0.007], clr, "hide", axis=R[:, 0])
        ball(b, path[-1], 0.008, clr, res=7)
    path = tr(
        [
            [0.027, -0.024, -0.026],
            [0.058, -0.038, -0.021],
            [0.077, -0.045, -0.006],
            [0.079 - 0.012 * tap, -0.035 + 0.009 * tap, 0.014 + 0.002 * tap],
        ]
    )
    if release:
        thumb = tr(
            [
                [0.008, -0.024, -0.029],
                [0.025, -0.052, -0.023],
                [0.048, -0.063, -0.015],
                [0.071, -0.067, -0.011],
            ]
        )
        path = path * (1 - release) + thumb * release
    tube(b, path, [0.023, 0.016, 0.013, 0.01], clr, "hide", axis=R[:, 1])
    ball(b, path[-1], 0.01, clr, res=9)


def drape(b, P, R):
    # Grip over the left shoulder of the coat, thumb behind the collar
    def tr(p):
        return A(p) @ R.T + P

    W = tr([-0.194, -0.132, -0.056])
    skinG = skin["G"]
    tube(
        b,
        tr([[-0.194, -0.132, -0.056], [-0.161, -0.118, -0.016], [-0.143, -0.124, 0.033]]),
        [0.027, 0.033, 0.031],
        skinG,
        "hide",
        axis=R[:, 0],
    )
    ball(b, tr([-0.146, -0.119, 0.018]), [0.047, 0.026, 0.051], skinG, "hide", R=R @ rot(0, 0, 19), res=12)
    for i in range(4):
        x = -0.103 - i * 0.019
        y = -0.122 - i * 0.007
        path = tr(
            [
                [x - 0.02, y + 0.019, 0.021],
                [x - 0.005, y + 0.012, 0.054],
                [x, y - 0.009, 0.073],
                [x, y - 0.031, 0.077],
                [x, y - 0.052, 0.076],
            ]
        )
        tube(b, path, [0.012, 0.011, 0.01, 0.009, 0.007], skinG, "hide", axis=R[:, 0])
        ball(b, path[-1], 0.0072, skinG, res=8)
    tube(
        b,
        tr([[-0.161, -0.108, -0.036], [-0.109, -0.118, -0.064], [-0.092, -0.156, -0.066]]),
        [0.017, 0.014, 0.01],
        skinG,
        "hide",
    )
    return W
