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
