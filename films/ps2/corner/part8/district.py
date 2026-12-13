from stage import *


def sign(name, label, color, ink, sub=""):
    im = Image.new("RGB", (768, 256), color)
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 756, 244), outline=ink, width=6)
    size = min(159, int(1010 / len(label)))
    font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf", size)
    d.text((384, 102 if sub else 125), label, fill=ink, anchor="mm", font=font)
    if sub:
        d.text(
            (384, 201),
            sub,
            fill=ink,
            anchor="mm",
            font=ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf", 36),
        )
    a = A(im).astype(float) * np.random.default_rng(888).normal(0.98, 0.055, (256, 768, 1))
    register(name, Image.fromarray(np.clip(a, 0, 255).astype("uint8")))


def panel(b, P, W, H, R, t, c=(1, 1, 1), m=11):
    q = A([[[-W, H, 0], [W, H, 0]], [[-W, -H, 0], [W, -H, 0]]])
    b.grid(q @ R.T + P, c, t, m, flip=True)


def branch(b, p, size, rng):
    for j in range(10):
        a = rng.uniform(0, 2 * pi)
        lift = rng.uniform(-0.4, 0.7)
        r = size * rng.uniform(0.34, 0.73)
        center = p + size * A([0.36 * sin(a), lift, 0.33 * cos(a)])
        ball(
            b,
            center,
            [r, r * 0.76, r],
            A([0.49, 0.656, 0.245]) * rng.uniform(0.75, 1.4),
            "mottle",
            5,
            res=7,
        )


def neighborhood(b):
    for nm, src in [
        ("stucco", "white_stucco"),
        ("planks", "weathered_plank_siding"),
        ("mottle", "forest_leaves_03"),
        ("sidewalk", "brushed_concrete"),
    ]:
        im = Image.open("media/part5/textures/" + src + ".jpg").convert("RGB").resize((512, 512))
        if nm == "mottle":
            im = im.convert("L").point(lambda v: v * 2.3 + 60).convert("RGB")
        register(nm, im)
    rng = np.random.default_rng(432)
    signs = [
        ("GARDENIA", "#772c32", "#ffe78f", "FLOWERS   •   GIFTS"),
        ("SUNRISE", "#0d5560", "#fff1c4", "CAFE   &   BAKERY"),
        ("TROPIC", "#c55429", "#ffefbf", "M O T E L"),
        ("LAUNDRY", "#15726f", "#fbebe0", "WASH   •   DRY"),
        ("RECORDS", "#672b41", "#ffe28d", "BUY   •   SELL"),
        ("CABANA", "#254535", "#ffe299", "FRESH   JUICE"),
    ]
    for name, bg, fg, sub in signs:
        sign(name, name, bg, fg, sub)
    sign("plate", "NO PLNS", "#eddfb8", "#1b2744", "S U N S H I N E")
    sign("address", "1427", "#194147", "#f8e6b1")
    glass = [0.222, 0.329, 0.335]
    metal = [0.187, 0.16, 0.129]
    cream = [0.96, 0.832, 0.612]
    colors = [
        [0.82, 0.48, 0.309],
        [1, 0.85, 0.58],
        [0.51, 0.73, 0.64],
        [0.87, 0.634, 0.409],
        [0.71, 0.291, 0.208],
    ]
    for side in [-1, 1]:
        R = rot(0, -side * 90)
        for i in range(17):
            z = -136 + i * 8

            def pt(depth, y, off=0):
                return [side * (6.65 - depth), y, z + off]

            name = signs[i % len(signs)][0]
            col = colors[(i + side) % len(colors)]
            height = 5 + (i % 3) * 1.6
            box(b, pt(-0.6, height * 0.5), [0.59, height * 0.5, 4], col, "stucco", 5, scale=2)
            box(b, pt(0.042, 0.428), [0.077, 0.35, 3.98], [0.632, 0.368, 0.242], "st_brick", 5, scale=6)
            for y in [3.4, height - 0.2]:
                box(b, pt(0.025, y), [0.195, 0.101, 4], cream, "stucco", 5, scale=3)
            for j in [-1, 1]:
                box(
                    b,
                    pt(0.036, 1.674, j * 1.925),
                    [0.021, 1.03, 1.55],
                    glass,
                    "st_window_shop",
                    11,
                    scale=1.5,
                )
                for pos in [-1.52, 0, 1.52]:
                    box(b, pt(0.078, 1.671, j * 1.925 + pos), [0.033, 1.067, 0.043], metal)
                for pos in [1.76, 2.37]:
                    box(b, pt(0.08, pos, j * 1.925), [0.031, 0.024, 1.55], cream)
                if height > 5:
                    box(b, pt(0.043, 4.64, j * 1.986), [0.084, 0.73, 0.74], cream)
                    box(b, pt(0.132, 4.64, j * 1.986), [0.031, 0.64, 0.67], glass, "st_window_upper", 11)
            panel(b, pt(0.121, 2.956), 1.32, 0.394, R, name, m=10)
            for j in range(16):
                box(
                    b,
                    pt(0.465, 2.608, (j - 7.5) * 0.467),
                    [0.496, 0.044, 0.234],
                    cream if j % 2 else col,
                    "twill",
                    11,
                    rot(0, 0, -side * 17),
                )
                box(
                    b,
                    pt(0.92, 2.406, (j - 7.5) * 0.467),
                    [0.026, 0.073, 0.234],
                    cream if j % 2 else col,
                    "twill",
                    11,
                )
            x = side * 5.39
            box(b, [x, 0.341, z + 3.52], [0.381, 0.23, 0.423], [0.67, 0.345, 0.235], "stucco", 5)
            tube(
                b,
                [[x, 0.45, z + 3.52], [x, 2.75, z + 3.52]],
                [0.112, 0.065],
                [0.44, 0.28, 0.17],
                "st_bark",
                5,
                res=8,
            )
            branch(b, A([x, 2.795, z + 3.52]), 1.04, rng)
            branch(b, A([x, 0.721, z + 3.52]), 0.528, rng)
            box(b, [side * 4.77, 0.078, z], [0.78, 0.082, 4], [1.1, 1.045, 0.952], "sidewalk", 5, scale=2)
            box(b, [side * 4.0, 0.064, z], [0.096, 0.074, 4], [0.88, 0.654, 0.372], "stucco", 5, scale=2)
            box(b, [side * 0.11, 0.015, z], [0.045, 0.005, 2.58], [1, 0.791, 0.4], "twill", 5)
            if side == -1 and i == 2:
                box(
                    b,
                    pt(0.19, 1.407, -1.2),
                    [0.12, 1.3, 1.58],
                    [0.887, 0.481, 0.239],
                    "st_brick",
                    5,
                    scale=3,
                )
                box(b, pt(0.34, 1.34, -1.14), [0.053, 1.18, 0.696], cream, "stucco", 11)
                box(b, pt(0.409, 1.316, -1.146), [0.029, 1.13, 0.625], [0.32, 0.36, 0.26], "planks", 11)
                panel(b, pt(0.454, 1.794, -1.146), 0.328, 0.119, R, "address")
                for j in [-1, 1]:
                    q = A(pt(0.795, 0.405, -1.14 + j * 0.967))
                    tube(
                        b,
                        [q - [0, 0.236, 0], q + [0, 0.218, 0]],
                        [0.153, 0.226],
                        [0.79, 0.327, 0.184],
                        "stucco",
                        5,
                    )
                    branch(b, q + [0, 0.455, 0], 0.484, rng)
                    for k in range(32):
                        ball(
                            b,
                            q + rng.uniform([-0.276, 0.46, -0.32], [0.279, 0.75, 0.33]),
                            0.05,
                            [1, 0.168, 0.196],
                            res=6,
                        )
    for z in np.arange(-130, 3, 7.6):
        box(b, [0, 0.007, z], [3.956, 0.006, 3.8], [0.497, 0.447, 0.429], "road", 5, scale=3)
    # Street furniture casts painted patches on the sidewalk. Utility lines sag between poles.
    for side in [-1, 1]:
        for z in range(-138, -6, 16):
            if side == -1 and z == -122:
                continue
            px = 4.31 * side
            bcol = [0.267, 0.204, 0.155]
            tube(b, [[px, 0.1, z], [px, 6.355, z]], [0.097, 0.061], bcol, "st_bark", 5, res=8)
            box(b, [px, 5.94, z], [0.72, 0.057, 0.06], bcol, "planks", 5)
            for dx in [-0.6, 0.6]:
                tube(b, [[px + dx, 5.96, z], [px + dx, 6.162, z]], 0.066, [0.3, 0.35, 0.34], res=6)
                tube(
                    b,
                    [[px + dx, 6.162 - 0.735 * sin(a * pi), z + a * 16] for a in np.linspace(0, 1, 10)],
                    0.017,
                    [0.154, 0.112, 0.106],
                    res=5,
                    axis=[1, 0, 0],
                )
            tube(
                b,
                [[px, 4.28, z], [px - side * 0.34, 4.73, z], [px - side * 1.56, 4.73, z]],
                0.051,
                [0.32, 0.294, 0.24],
                res=7,
                axis=[0, 0, 1],
            )
            ball(b, [px - side * 1.46, 4.664, z], [0.326, 0.105, 0.143], [0.33, 0.31, 0.27], "twill", res=8)
            ball(b, [px - side * 1.46, 4.604, z], [0.277, 0.071, 0.126], [1, 0.846, 0.62], m=6, res=8)
            if z in [-42, -90, -26]:
                for j in (-1, 1):
                    box(
                        b,
                        [px - side * 0.14, 0.55, z + j * 0.46],
                        [0.21, 0.39, 0.15],
                        [0.37, 0.427, 0.442] if j == 1 else [0.872, 0.417, 0.14],
                        "twill",
                        5,
                    )
                    box(b, [px - side * 0.14, 0.99, z + j * 0.46], [0.239, 0.06, 0.186], cream, "twill", 5)
    for z in [-22, -67, -104, -142]:
        for i in range(10):
            box(b, [(i - 4.5) * 0.768, 0.017, z], [0.23, 0.004, 1.203], [0.83, 0.79, 0.683], "road", 5)
        for s in [-1, 1]:
            box(b, [1.97 * s, 0.019, z + 1.935], [1.73, 0.004, 0.1], [0.816, 0.788, 0.68], "road", 5)
    # silhouettes at the end of the avenue
    for j in range(19):
        h = 7.5 + 8.4 * (1 + sin(j * 31.772))
        x = -52 + 5.8 * j
        for z in [-166, 28]:
            box(
                b,
                [x, h * 0.5, z],
                [2.63, h / 2, 3],
                [0.36, 0.422, 0.527],
                "st_window_upper",
                11,
                scale=[5, h],
            )
            box(b, [x, h + 0.31, z], [1.39, 0.42, 1.3], [0.28, 0.27, 0.32], "stucco", 5)
            tube(b, [[x, h, z], [x, h + 3.6, z]], 0.056, [0.25, 0.25, 0.24], res=5)
    # Traffic lights over the intersection
    for z in [-24, -69, -106, -144]:
        cable = A([[4.31 * s, 5.57 + 0.63 * s * s, z] for s in np.linspace(-1, 1, 11)])
        tube(b, cable, 0.023, [0.144, 0.134, 0.12], res=5, axis=[0, 0, 1])
        for x in [-1.84, 1.84]:
            box(b, [x, 5.091, z], [0.19, 0.638, 0.17], [0.815, 0.459, 0.083], "twill", 5)
            for k in [-1, 1]:
                box(b, [x, 5.08, z + k * 0.18], [0.164, 0.596, 0.016], [0.16, 0.137, 0.119])
                for i in range(3):
                    y = 5.433 - i * 0.35
                    ball(
                        b,
                        [x, y, z + 0.19 * k],
                        [0.126, 0.126, 0.048],
                        ([1, 0.205, 0.092] if z == -24 else [0.142, 0.268, 0.166])
                        if i == 0
                        else [0.094, 0.134, 0.126]
                        if i == 1 or z == -24
                        else [0.32, 0.969, 0.68],
                        m=6,
                        res=8,
                    )
    # Before opening. Delivery wagons and taxis occupy the curb lanes.
    sign("cab", "TAXI", "#ffc243", "#29252a")
    for index, (x, z) in enumerate(
        [(3.04, -111), (3.02, -84), (3.05, -47), (-3.02, -17), (3.08, -129), (-3.05, -146), (3.01, -75)]
    ):
        cab = index % 2 == 1
        body = (
            [0.97, 0.57, 0.101]
            if cab
            else ([0.36, 0.515, 0.512] if index % 3 == 0 else [0.725, 0.772, 0.823])
        )
        rubber = [0.126, 0.126, 0.137]
        chrome = [0.614, 0.577, 0.5]

        def part(p, r, c, t="", m=11):
            box(b, A([x, 0, z]) + p, r, c, t, m)

        ball(b, [x, 0.028, z], [1.03, 0.012, 2.27], [0.16, 0.135, 0.124], res=12)
        part([0, 0.55, 0], [0.779, 0.311, 1.929], body, "twill")
        part([0, 0.848, 0], [0.753, 0.048, 1.936], body)
        part([0, 0.576, 0], [0.799, 0.045, 1.931], rubber)
        length = 1.17 if cab else 1.52
        for s in [-1, 1]:
            part([0, 0.4, s * 1.96], [0.81, 0.092, 0.072], chrome)
            part([0.54 * s, 0.695, 1.945], [0.182, 0.085, 0.024], [0.937, 0.876, 0.574])
            part([0.54 * s, 0.68, -1.946], [0.132, 0.096, 0.035], [0.813, 0.117, 0.087])
            for zz in [-1.27, 1.27]:
                point = A([x + 0.776 * s, 0.314, z + zz])
                tube(b, [point - [0.085, 0, 0], point + [0.085, 0, 0]], 0.283, rubber, res=12)
                for k, c in enumerate([rubber, chrome, rubber]):
                    ball(
                        b,
                        point + [s * (0.092 + 0.016 * k), 0, 0],
                        [0.032, 0.285 - 0.103 * k, 0.285 - 0.103 * k],
                        c,
                        res=10,
                    )
            part([s * 0.738, 1.08, 0.01], [0.024, 0.254, 0.039], body)
            part([s * 0.796, 0.974, 0.829], [0.122, 0.057, 0.092], rubber)
        part([0, 1.35, -0.16], [0.707, 0.052, length - 0.182], body, "twill")
        for i, j in [(0, 1), (1, 2), (2, 3), (3, 0)]:
            u = A([[-1, -1], [-1, 1], [1, 1], [1, -1]])[[i, j]]
            q = A(
                [
                    [[x + xx * rx, y, z + zz * (length - dz) - 0.16] for xx, zz in u]
                    for rx, y, dz in [(0.756, 0.881, 0), (0.694, 1.348, 0.241)]
                ]
            )
            b.grid(q, [0.19, 0.292, 0.345], "twill", 11)
            tube(b, q[:, 0], 0.046, body, res=5)
        if cab:
            part([0, 1.483, 0], [0.326, 0.099, 0.133], [1, 0.657, 0.254])
            for s in [-1, 1]:
                panel(b, [x, 1.482, z + s * 0.146], 0.29, 0.09, rot(0, 90 - 90 * s), "cab")
