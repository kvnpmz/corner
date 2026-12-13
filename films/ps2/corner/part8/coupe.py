from district import *
from wardrobe import *

tile = json.load(open("media/tex/p4/tiles.json"))["tiles"]


def setpiece(b, name):
    j, data = glb.read("media/" + name + ".glb")
    for node in j["nodes"]:
        if "mesh" not in node:
            continue
        matx = A(node.get("matrix", np.eye(4))).reshape(4, 4).T
        for mesh in j["meshes"][node["mesh"]]["primitives"]:
            nm = j["materials"][mesh["material"]]["name"]
            a = mesh["attributes"]

            def acc(k):
                return glb.accessor(j, data, a[k])

            f = glb.accessor(j, data, mesh["indices"]).reshape(-1, 3)
            p = trans(acc("POSITION"), matx)
            uv = acc("TEXCOORD_0")
            n = acc("NORMAL") @ matx[:3, :3].T
            if name in ["set", "cards"]:
                if nm == "car_paint":
                    continue
                if nm in ("metal", "signband"):
                    center = p[f].mean(1)
                    f = f[~((abs(center[:, 0] - 3.34) < 1.12) & (center[:, 1] < 1.7))]
                    if not len(f):
                        continue
                t = "st_" + nm
                if t not in textures:
                    register(t, Image.open("media/" + tile[t][0]))
                c = {
                    "stucco_warm": [1.1, 0.68, 0.44],
                    "stucco_green": [0.54, 0.93, 0.79],
                    "stucco_pink": [1, 0.6, 0.54],
                    "awning": [1, 0.42, 0.34],
                    "palm_frond": [0.76, 0.96, 0.62],
                    "shrub": [0.75, 1, 0.62],
                }.get(nm, [1, 1, 1])
                b.add(p, n, uv / (tile[t][1] if name == "set" else 1), f, c, t, 5)
            elif nm == "Material_0":
                col = acc("COLOR_0")[:, :3] / 255.0
                palette = {
                    27: [0.105, 0.092, 0.115],
                    57: [0.819, 0.781, 0.67],
                    145: [0.18, 0.123, 0.086],
                    149: [1, 0.94, 0.77],
                    178: [0.96, 0.571, 0.582],
                    185: [0.28, 0.28, 0.28],
                    190: [0.32, 0.229, 0.23],
                    241: [0.64, 0.078, 0.067],
                    165: [0.108, 0.101, 0.098],
                    237: [1, 0.7, 0.37],
                }
                if "door" in name:
                    p += [-0.955, 0, 0.4]
                ids = acc("COLOR_0")[:, 0]
                for i, color in palette.items():
                    col[ids == i] = color
                if node["name"].startswith("Mesh_"):
                    col[ids == 190] = [0.74, 0.72, 0.65]
                    col[ids == 241] = [0.242, 0.231, 0.244]
                b.add(p, n, uv, f, col, "", 0)


def street():
    b = Batch()
    setpiece(b, "set")
    setpiece(b, "cards")
    neighborhood(b)
    box(b, [0, 0, -65], [80, 60, 131], [1] * 3, m=8)
    for z in (-155, 14):
        for j in range(14):
            x = (j - 7) * 6
            height = 7 + 5 * sin(j * 1.73)
            box(
                b,
                [x, height / 2, z],
                [3.02, height / 2, 2.9],
                [0.454, 0.376, 0.364],
                "st_brick",
                5,
                scale=4,
            )
            for h in np.arange(1.6, height - 0.55, 2.28):
                box(
                    b,
                    [x, h, z + (3 if z < 0 else -3)],
                    [2.4, 0.62, 0.18],
                    [0.226, 0.28, 0.284],
                    "st_window_upper",
                    11,
                    scale=[3, 1],
                )
    return b


def seat(b, x, y, z, width, height, depth, lean=0):
    r = rot(-lean)
    a = np.linspace(-pi, pi, 29)

    def tr(p):
        return A(p) @ r.T + [x, y, z]

    def panel(ww, dd, rows, t, col, dx=0, dz=0):
        q = []
        for v, scale in rows:
            xx = np.sign(np.sin(a)) * abs(np.sin(a)) ** 0.53
            zz = np.sign(np.cos(a)) * abs(np.cos(a)) ** 0.53
            q.append(np.stack([dx + ww * scale * xx, a * 0 + v * height, dz + dd * scale * zz], 1))
        b.grid(tr(q), col, t, 4)
        return tr(q)

    l = [
        (-0.504, 0.0),
        (-0.50, 0.79),
        (-0.45, 0.99),
        (-0.20, 1),
        (0.28, 0.984),
        (0.432, 0.938),
        (0.488, 0.83),
        (0.5, 0.74),
        (0.5, 0),
    ]
    q = panel(width, depth, l, "twill", [0.41, 0.248, 0.215])
    for k in [1, 6]:
        tube(b, q[k], 0.003, [0.65, 0.415, 0.308], res=5)
    panel(
        width * 0.695,
        0.022,
        [(-0.4, 0.04), (-0.36, 0.94), (-0.24, 1), (0.27, 0.94), (0.38, 0.85), (0.4, 0.01)],
        "seat",
        [0.56, 0.378, 0.29],
        dz=depth * 0.89,
    )
    for side in [-1, 1]:
        panel(
            width * 0.162,
            depth * 0.57,
            l[1:-1],
            "twill",
            [0.46, 0.25, 0.192],
            side * width * 0.807,
            depth * 0.6,
        )


def cabin(cutaway=False):
    car = Batch()
    trim = [0.196, 0.134, 0.125]
    chrome = [0.55, 0.49, 0.45]
    if not cutaway:
        box(car, [0, 1.273, -0.604], [1.04, 0.013, 1.243], [0.39, 0.314, 0.255], "twill", 4, scale=3)
    box(car, [0, 0.23, -0.32], [0.82, 0.04, 1.1], trim, "twill", 4)
    seat(car, 0, 0.613, -1.176, 0.674, 0.602, 0.076, 14)
    seat(car, 0, 0.306, -0.931, 0.702, 0.124, 0.215)
    for i in [-1, 1]:
        box(car, [i * 0.802, 0.564, -0.302], [0.041, 0.246, 0.795], trim, "twill", 4)
        box(car, [i * 0.76, 0.766, -0.33], [0.023, 0.043, 0.746], [0.42, 0.197, 0.147], "twill", 4)
        box(car, [i * 0.743, 0.719, -0.33], [0.01, 0.008, 0.73], chrome, m=7)
        box(car, [i * 0.734, 0.618, -0.03], [0.02, 0.024, 0.074], chrome, m=7)
        if not cutaway or i > 0:
            tube(car, [[i * 0.785, 0.802, -0.51], [i * 0.683, 1.29, -0.62]], 0.046, trim, "twill")
    box(car, [0, 0.638, 0.59], [0.805, 0.158, 0.163], trim, "twill", 4)
    for i in (-1, 1):
        box(car, [i * 0.697, 0.764, 0.729], [0.133, 0.014, 0.029], [0.083, 0.082, 0.075], "seat")
    box(car, [0, 0.781, 0.612], [0.629, 0.024, 0.134], [0.266, 0.172, 0.139], "hide", 4)
    tube(car, [[-0.595, 0.802, 0.59], [0.555, 0.802, 0.59]], 0.005, [0.538, 0.392, 0.311], res=6)
    box(car, [0, 0.752, 0.442], [0.75, 0.027, 0.048], [0.38, 0.22, 0.15], "twill")
    for i in range(8):
        box(car, [0, 0.675 + i * 0.009, 0.422], [0.12, 0.002, 0.005], chrome)
    seats = []
    for x in [-0.42, 0.42]:
        b = Batch()
        seat(b, x, 0.601, -0.392, 0.23, 0.618, 0.073, 21)
        seat(b, x, 0.289, -0.04, 0.235, 0.14, 0.246)
        for i in (-1, 1):
            tube(b, [[x + i * 0.087, 0.847, -0.48], [x + i * 0.087, 1.018, -0.485]], 0.009, chrome, m=7)
        seat(b, x, 1.012, -0.495, 0.145, 0.18, 0.061, 6)
        seats.append(b)
    a = np.linspace(0, 2 * pi, 41)
    C = A([0.42, 0.752, 0.205])
    wh = Batch()
    tube(
        wh,
        C + 0.192 * A([np.cos(a), np.sin(a) * 0.91, np.sin(a) * 0.41]).T,
        0.018,
        [0.148, 0.124, 0.126],
        "hide",
        res=10,
        axis=[0, 0, 1],
    )
    for dx, dy in [(0.19, 0.012), (-0.19, 0.012), (0, -0.18)]:
        tube(wh, [C, C + [dx, dy, dy * 0.465]], [0.033, 0.021], trim)
    ball(wh, C, [0.086, 0.058, 0.049], trim, "twill")
    return car, *seats, wh


def coupe():
    b = Batch()
    setpiece(b, "part4/car_cut_uv")
    setpiece(b, "part4/car_door_w_uv")
    j, data = glb.read("media/part4/car_cut_uv.glb")
    a = j["meshes"][-1]["primitives"][0]
    attr = a["attributes"]
    p = glb.accessor(j, data, attr["POSITION"]) + [0, 0.014, 0]
    f = glb.accessor(j, data, a["indices"])
    n = glb.accessor(j, data, attr["NORMAL"])
    b.add(p, n, p[:, [0, 1]], f, [0.199, 0.25, 0.29], "twill", 13)
    for k in [-1, 1]:
        box(b, [k * 0.746, 0.578, -2.215], [0.17, 0.061, 0.021], [1, 0.116, 0.051], m=6)
        box(b, [k * 0.746, 0.594, -2.239], [0.145, 0.015, 0.002], [1, 0.616, 0.243], m=6)
        box(b, [k * 0.656, 0.27, -2.29], [0.073, 0.062, 0.065], [0.26, 0.241, 0.21], m=7)
        box(b, [k * 0.658, 0.271, -2.356], [0.065, 0.049, 0.003], [0.082, 0.067, 0.087])
    box(b, [0, 0.576, -2.235], [0.265, 0.098, 0.022], [0.13, 0.097, 0.077])
    panel(b, [0, 0.573, -2.259], 0.247, 0.082, rot(0, 180), "plate", m=10)
    for r in [1, 1.125, 1.26]:
        ball(b, [0, 0.021 + 0.014 / r, 0], [r, 0.01, 2.22 * r], [0.105 * r, 0.086 * r, 0.087 * r], res=16)
    return b


def liner():
    b = Batch()
    for z in [0.23, -0.19, -0.63, -1.05]:
        box(b, [0, 1.251, z], [0.79, 0.011, 0.012], [0.305, 0.218, 0.175], "twill", 4)
    box(b, [0, 1.228, -0.18], [0.092, 0.027, 0.052], [0.26, 0.201, 0.16], "twill")
    box(b, [0, 1.199, -0.186], [0.07, 0.004, 0.038], [0.64, 0.512, 0.331], "seat")
    for i in [-1, 1]:
        box(b, [i * 0.738, 1.232, -0.33], [0.06, 0.048, 0.85], [0.302, 0.225, 0.182], "seat", 4)
        tube(
            b,
            [[i * 0.683, 0.807, -1.186], [i * 0.682, 1.262, -0.926]],
            0.078,
            [0.228, 0.164, 0.158],
            "twill",
            4,
        )
        tube(
            b,
            [[i * 0.716, 0.818, -0.51], [i * 0.716, 1.254, -0.601]],
            0.048,
            [0.24, 0.167, 0.156],
            "twill",
            4,
        )
    box(b, [0, 0.861, -1.321], [0.71, 0.054, 0.12], [0.261, 0.176, 0.141], "seat", 4)
    for i in [-1, 1]:
        ball(b, [i * 0.483, 0.911, -1.298], [0.12, 0.026, 0.073], [0.112, 0.096, 0.095], "seat", 4)
    for i in range(6):
        box(b, [0, 0.875 + 0.048 * i, -1.64 + 0.089 * i], [0.681, 0.0013, 0.002], [0.39, 0.217, 0.139], m=4)
    return b


def driving_hand(b, side, steer=0, release=0):
    # Fingers follow the rim in wheel space. Keep the wrist attached to the forearm.
    psi = radians(36 if side == -1 else 23)
    a = pi - psi if side == -1 else psi
    a += radians(steer)
    norm = unit(A([0, -0.41, 0.91]))

    def rim(t):
        return A([cos(t), 0.91 * sin(t), 0.41 * sin(t)])

    C = A([0.42, 0.752, 0.205])
    r = unit(rim(a))
    t = unit(np.cross(norm, r))
    basis = np.stack((t, norm, -r), axis=1)
    center = C + 0.192 * r
    center += release * A([0.044 * side, -0.017, -0.067])
    palm = center + r * 0.021 - norm * 0.037
    wrist = palm - norm * 0.046 + r * 0.008 - [0, 0.036, 0]
    clr = A(skin["G"]) * 1.08
    tube(b, [wrist, palm, palm + 0.014 * norm], [0.029, 0.032, 0.026], clr, "hide", axis=t)
    ball(b, palm, [0.044, 0.04, 0.024], clr, "hide", res=10, R=basis)
    for i in range(4):
        rr = rim(a + (0.15 - 0.1 * i) * side)
        pt = C + 0.192 * rr + release * A([0.044 * side, -0.017, -0.067])
        path = [
            pt + norm * (u + release * max(0.0, 0.019 - v)) + rr * (v + release * max(0, 0.031 - v))
            for u, v in [
                (-0.044, 0.024),
                (-0.011, 0.024),
                (0.014, 0.023),
                (0.027, 0.009),
                (0.024, -0.012),
                (0.007, -0.022),
            ]
        ]
        tube(b, path, [0.012, 0.011, 0.0105, 0.010, 0.009, 0.007], clr, "hide", res=7, axis=t)
        ball(b, path[-1], 0.007, clr, res=6)
    thumb = [
        palm - 0.027 * t * side,
        center - norm * 0.026 - r * 0.009 - 0.04 * t * side,
        center - r * 0.03 - 0.033 * t * side,
    ]
    tube(b, thumb, [0.021, 0.016, 0.012], clr, "hide", res=8, axis=t)
    ball(b, thumb[-1], 0.012, clr, res=6)
    return wrist
