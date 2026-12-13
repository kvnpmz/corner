from diner import *


def regular(i, x, yaw):
    b = Batch()
    j, data = glb.read(f"media/part3/extra{i}_sit_booth.glb")
    R = rot(0, yaw)
    for k, m in enumerate(j["meshes"]):
        mesh = m["primitives"][0]
        a = mesh["attributes"]

        def acc(k):
            return glb.accessor(j, data, a[k])

        f = glb.accessor(j, data, mesh["indices"]).reshape(-1, 3)
        p = acc("POSITION")
        n = acc("NORMAL")
        color = (
            ([0.7, 0.469, 0.28] if i == 1 else [0.186, 0.137, 0.116])
            if k == 1
            else [
                [0.9, 0.775, 0.657],
                [],
                [0.4, 0.3, 0.27],
                [0.4, 0.3, 0.27],
                [0.858, 0.47, 0.24],
                [1.34, 0.84, 0.6] if i == 1 else [0.47, 0.92, 0.95],
                [0.5, 0.5, 0.61],
            ][k]
        )
        tex = ""
        uv = np.zeros((len(p), 2))
        if "TEXCOORD_0" in a:
            uv = acc("TEXCOORD_0")
            t = j["materials"][mesh["material"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
            v = j["bufferViews"][j["images"][j["textures"][t]["source"]]["bufferView"]]
            o = v.get("byteOffset", 0)
            tex = f"diner{i}_{k}"
            register(tex, Image.open(io.BytesIO(data[o : o + v["byteLength"]])).resize((384, 384)))
        b.add(p @ R.T + [x, 0.673, -1.348], n @ R.T, uv, f, color, tex, 20)
    return b


def cook():
    b = Batch()
    shirt = [0.91, 0.871, 0.766]
    brown = [0.594, 0.325, 0.19]
    ball(b, [0, 1.207, 0], [0.221, 0.376, 0.149], shirt, "tee", 20, res=16)
    box(b, [0, 1.148, 0.126], [0.143, 0.172, 0.026], green, "twill", 20)
    for j in (-1, 1):
        tube(
            b,
            [[0.15 * j, 1.242, 0.146], [0.107 * j, 1.467, 0.081], [0.096 * j, 1.558, 0.019]],
            [0.018, 0.018, 0.014],
            green,
            m=20,
        )
        tube(
            b,
            [[0.17 * j, 1.421, 0.01], [0.236 * j, 1.296, 0.054], [0.25 * j, 1.214, 0.119]],
            [0.08, 0.071, 0.072],
            shirt,
            "tee",
            20,
        )
        tube(
            b,
            [[0.241 * j, 1.236, 0.101], [0.248 * j, 1.114, 0.17], [0.156 * j, 1.045, 0.343]],
            [0.055, 0.051, 0.035],
            brown,
            m=20,
        )
        ball(b, [0.148 * j, 1.035, 0.355], [0.044, 0.038, 0.065], brown, m=20)
    cylinder(b, [0, 1.493, 0.024], 0.064, 0.111, brown, m=20)
    ball(b, [0, 1.624, 0.054], [0.094, 0.133, 0.106], brown, "hide", 20, res=14)
    ball(b, [0, 1.662, -0.002], [0.103, 0.109, 0.087], dark, m=20)
    for j in (-1, 1):
        ball(b, [j * 0.092, 1.627, 0.046], [0.017, 0.028, 0.02], brown, m=20)
        ball(b, [j * 0.037, 1.635, 0.149], [0.019, 0.009, 0.007], dark, m=20)
        tube(b, [[j * 0.016, 1.653, 0.147], [j * 0.064, 1.646, 0.129]], 0.007, dark, m=20)
    ball(b, [0, 1.611, 0.163], [0.021, 0.027, 0.032], brown, m=20)
    ball(b, [0, 1.586, 0.157], [0.049, 0.013, 0.012], dark, m=20)
    ball(b, [0, 1.734, 0.044], [0.111, 0.054, 0.134], cream, "tee", 20)
    box(b, [0, 1.72, 0.041], [0.113, 0.039, 0.093], cream, "twill", 20, R=rot(6))
    box(b, [0, 1.692, 0.137], [0.113, 0.009, 0.004], red, m=20)
    return b


def service():
    return regular(1, -0.694, 171), regular(2, 1.388, -148), cook()


def staff(group, f):
    t = f / 30
    for i, b in enumerate(group[:2]):
        b.draw([0.009 * sin(t * 1.71 + i), 0.003 * cos(t * 1.564 + i), 0.009 * sin(t * 1.21 + i * 2)])
    x = 1.5 * sin(0.408 * t + 0.28) + 0.31 * sin(0.71 * t)
    group[2].draw([x, cos(4 * t) * 0.014 - 0.052 * (1 + sin(1.6 * t)), -2.71 + 0.056 * cos(t)])


def outside(b):
    for s in (-1, 1):
        for z in np.arange(-8.9, 4.0, 2.1):
            for h in [0.552, 1.154, 1.763]:
                box(b, [s * 6.036, h, z], [0.022, 0.043, 0.989], wood, m=20)
            for j in [-0.97, -0.5, 0, 0.5, 0.97]:
                box(b, [s * 6.021, 1.183, z + j], [0.034, 0.578, 0.024], cream, m=19)
            box(b, [s * 5.85, 1.763, z], [0.281, 0.046, 1.014], red if z < -2 else green, m=20)
            for j in [-0.693, -0.346, 0, 0.346, 0.693]:
                box(b, [s * 5.561, 1.714, z + j], [0.026, 0.075, 0.069], cream, m=19)
            box(b, [s * 5.718, 0.24, z + 0.34], [0.17, 0.24, 0.816], wood, m=20)
            for i in range(6):
                ball(
                    b,
                    [s * 5.7, 0.526, z - 0.25 + i * 0.21],
                    [0.153, 0.225 + 0.093 * sin(i), 0.272],
                    [0.382, 0.542, 0.183],
                    "plaster",
                    19,
                )
        for z in [-5, -1.48, 0.78]:
            tube(b, [[s * 4.63, 0, z], [s * 4.63, 2.221, z]], 0.047, dark, m=20)
            box(b, [s * 4.63, 1.99, z], [0.089, 0.159, 0.091], cream, m=18)
            box(b, [s * 4.63, 2.17, z], [0.134, 0.034, 0.135], dark, m=20)
    for x in [-2.26, 2.26]:
        for z in [-0.31, 0.41]:
            box(b, [x, 0.907, z], [0.111, 0.097, 0.267], wood, "plank", 19)
            for j in range(11):
                pt = A([x, 0.956, z + 0.18 * cos(j * 5)])
                dr = A([0.17 * sin(j * 3), 0.22 + 0.08 * sin(j * 6.47), 0.08 * cos(j)])
                tube(
                    b,
                    [pt, pt + dr * 0.81, pt + dr + [0, -0.062, 0.035]],
                    [0.014, 0.041, 0.002],
                    [0.184 + 0.11 * sin(j), 0.361, 0.147],
                    "plaster",
                    19,
                    res=6,
                )
