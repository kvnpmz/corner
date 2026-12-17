"""La Marina. Painted sky, terraced houses and the stone loggia."""

from craft import *
from functools import lru_cache
from stage import Batch
import garden


def tower(m):
    stone = [0.69, 0.57, 0.58]
    trim = [0.76, 0.73, 0.78]
    shadow = "28203a"
    for y, h, w, c in [
        (0.215, 0.31, 0.09, stone),
        (0.402, 0.014, 0.104, trim),
        (0.534, 0.012, 0.104, trim),
        (0.551, 0.01, 0.11, shadow),
        (0.562, 0.008, 0.115, trim),
        (0.754, 0.01, 0.105, trim),
        (0.77, 0.007, 0.117, shadow),
        (0.782, 0.008, 0.118, trim),
    ]:
        m.box([0, y, 0], [w, h, w], c, "salt", 0, tile=[1, 2])
    for ang in [0, -90, 90, 180]:
        with m.at(O, rot(0, ang)):
            m.box([0, 0.659, 0.075], [0.09, 0.09, 0.012], shadow, "pitted")
            m.panel([0, 0.648, 0.088], 0.115, 0.145, [0.99, 0.62, 0.47], "glass", 6)
            for x in [-0.079, 0.079]:
                m.box([x, 0.656, 0.08], [0.022, 0.095, 0.022], stone, "salt")
                m.box([x, 0.679, 0.08], [0.028, 0.011, 0.028], trim, "salt")
                m.box([x, 0.459, 0.08], [0.014, 0.068, 0.018], stone, "salt")
            theta = np.linspace(-pi * 0.5, pi * 0.5, 15)

            def band(r, z):
                return np.stack([np.sin(theta) * r, 0.67 + r * np.cos(theta), np.full_like(theta, z)], 1)

            m.grid([band(0.052, 0.104), band(0.083, 0.102)], trim, "salt", 2)
            m.box([0, 0.741, 0.083], [0.093, 0.011, 0.015], stone, "salt")
            m.rod([[0, 0.724, 0.095], [0, 0.661, 0.094]], 0.004, "281916")
            m.lathe(
                [0, 0.64, 0.095],
                [(-0.022, 0.039), (-0.01, 0.028), (0.024, 0.018), (0.026, 0.004)],
                "4d2b23",
                "pitted",
                0,
                8,
            )
    m.lathe(
        [0, 0.79, 0],
        [(0, 0.118), (0.064, 0.097), (0.092, 0.065), (0.11, 0.025), (0.116, 0.01)],
        "42536a",
        "pitted",
        0,
        10,
    )
    m.lathe(
        [0, 0.899, 0], [(0, 0.041), (0.033, 0.022), (0.046, 0.023), (0.066, 0.003)], "d09e64", "pitted"
    )
    m.rod([[0, 0.938, 0], [0, 1.02, 0]], 0.004, "4f3332")
    m.rod([[-0.022, 0.994, 0], [0.022, 0.994, 0]], 0.004, "4f3332")


def town(m):
    rng = np.random.default_rng(975)
    # Headland in three depths.
    for z, y1, color in [(-2.67, 0.308, "494063"), (-2.4, 0.245, "383252"), (-2.23, 0.209, "272545")]:
        x = np.linspace(-1.75, 1.75, 102)
        y = (
            y1
            + 0.047 * np.sin(x * 16 + 12 * z)
            + 0.021 * rng.random(len(x))
            + 0.095 * np.cos(6 * x + 4 * z)
        )
        ridge = np.stack([x, y, np.full_like(x, z)], 1)
        m.grid(
            [ridge * [1, 0, 1] + [0, -0.07, 0], ridge], color, "salt", 6, uv=cloth(2, len(x) - 1) * [5, 1]
        )
        for i in range(86):
            u = rng.uniform(-0.84, 1.13)
            m.ball(
                [u, rng.uniform(0.035, 0.085) + 0.052 * abs(u), z + 0.01],
                rng.uniform(0.002, 0.005),
                [1.6, 1.18, 0.68],
                "glass",
                6,
                6,
            )
    for j in range(3):
        for i in range(12):
            x = 0.09 + i * 0.142 + 0.065 * (j % 2)
            z = -2.045 + 0.33 * j - 0.041 * rng.random()
            y = 0.099 + 0.27 * np.exp(-(((x - 0.82) / 0.36) ** 2)) + 0.2 * rng.random() - 0.13 * j
            with m.at([x, y, z], rot(0, rng.uniform(-28, 15))):
                w = 0.066 + rng.random() * 0.039
                hue = rgb(["b96d57", "a07763", "8f6355", "c99a6d", "947271", "985845"][rng.integers(6)])
                m.box([0, -0.283, 0], [w, 0.282, 0.082], hue * [1, 0.99, 1.18], "salt", 0, tile=[1, 3])
                for s in [-1, 1]:
                    m.box(
                        [0, 0.012, s * 0.047],
                        [w + 0.013, 0.009, 0.058],
                        [0.67, 0.59, 0.65],
                        "terra",
                        0,
                        rot(s * 25),
                        tile=[1, 0.75],
                    )
                for k in range(3):
                    for u in [-0.5, 0.5]:
                        if rng.random() < 0.12:
                            continue
                        p = A([u * w, -0.061 - k * 0.104, 0.084])
                        m.box(p, [0.019, 0.032, 0.003], "282039", "grain")
                        if rng.random() < 0.56:
                            m.panel(p + [0, 0, 0.004], 0.029, 0.053, [1.12, 0.94, 0.93], "glass", 6)
                        m.box(p - [0, 0.031, 0], [0.024, 0.003, 0.007], "a58b74", "salt")
    with m.at([0.618, 0, -1.69], rot(0, -16)):
        tower(m)
    for x, y, z in [
        (0.77, 0.48, -1.29),
        (0.67, 0.31, -1.33),
        (0.733, 0.32, -1.356),
        (0.562, 0.4, -0.79),
        (0.522, 0.219, -0.8),
    ]:
        m.lathe(
            [x, y, z],
            [(-0.32, 0.012), (-0.19, 0.046), (-0.06, 0.041), (0.111, 0.024), (0.19, 0.003)],
            "222335",
            "salt",
            0,
            8,
            tile=[1, 3],
        )
        for i in range(21):
            u = rng.uniform(-0.189, 0.18)
            d = 0.03 * (0.185 - u) ** 0.57
            m.ball(
                [x + rng.uniform(-1.68, 1.68) * d, y + u, z + rng.uniform(0.01, 0.026)],
                [d * 1.7, d * 3, d],
                shade([0.22, 0.22, 0.23], rng.uniform(0.56, 1.44)),
                "salt",
                0,
                8,
                rot(0, 0, rng.uniform(-34, 34)),
            )


def lamp(m):
    bronze = "673e23"
    iron = "382222"
    brass = "f0ac54"
    # Wall shoe, curling stay and suspension.
    # Double suspension from the beam.
    m.rod([[0, 0.174, 0], [0, 0.318, 0]], 0.007, iron, "pitted", N=6)
    m.ball([0, 0.214, 0], [0.014, 0.018, 0.014], bronze, "pitted")
    m.rod(
        [
            [0, 0.245, 0],
            [0, 0.278, -0.034],
            [0, 0.286, -0.085],
            [0, 0.279, -0.157],
            [0, 0.248, -0.193],
            [0, 0.17, -0.19],
        ],
        0.006,
        iron,
        "pitted",
        axis=X,
    )
    m.box([0, 0.065, -0.194], [0.041, 0.126, 0.018], iron, "pitted")
    m.box([0, 0.073, -0.17], [0.024, 0.099, 0.007], bronze, "pitted")
    m.rod(
        [[0, 0.068, -0.18], [0, 0.135, -0.087], [0, 0.174, -0.022], [0, 0.175, 0.005]],
        0.009,
        iron,
        "pitted",
        axis=X,
    )
    m.rod(
        [
            [0, 0.169, -0.183],
            [0, 0.19, -0.124],
            [0, 0.201, -0.047],
            [0, 0.198, 0.004],
            [0, 0.183, 0.018],
            [0, 0.169, 0],
            [0, 0.135, 0],
        ],
        0.008,
        iron,
        "pitted",
        axis=X,
    )
    m.lathe(
        O,
        [(0.089, 0.11), (0.1, 0.11), (0.105, 0.091), (0.147, 0.019), (0.164, 0.014), (0.167, 0.004)],
        bronze,
        "pitted",
        0,
        6,
    )
    m.lathe(O, [(0.084, 0.104), (0.091, 0.109)], brass, "pitted", 21, 6)
    m.lathe(
        O,
        [
            (-0.158, 0.004),
            (-0.133, 0.021),
            (-0.122, 0.014),
            (-0.107, 0.046),
            (-0.101, 0.085),
            (-0.09, 0.087),
            (-0.087, 0.036),
        ],
        bronze,
        "pitted",
        0,
        6,
    )
    m.lathe(O, [(-0.092, 0.086), (-0.085, 0.084)], brass, "pitted", 21, 6)
    for i in range(6):
        with m.at(O, rot(0, i * 60)):
            m.rod([[0, -0.091, 0.078], [0, 0.096, 0.097]], 0.0054, "653914", "pitted", N=6)
            m.ball([0, 0.093, 0.103], 0.0051, brass, "pitted", 21, 8)
            m.ball([0, -0.09, 0.082], 0.0047, brass, "pitted", 21, 8)
        with m.at(O, rot(0, 30 + i * 60)):
            m.grid(
                [
                    [[-0.049, 0.09, 0.084], [0.049, 0.09, 0.084]],
                    [[-0.04, -0.09, 0.067], [0.04, -0.09, 0.067]],
                ],
                [1.41, 0.85, 0.66],
                "glass",
                6,
            )
            m.rod(
                [[-0.046, 0.065, 0.082], [0, 0.031, 0.079], [0.046, 0.065, 0.082]], 0.0027, "814020", N=4
            )


def house(m):
    # Recessed wall with light and weathering baked in its paint.
    m.box([-0.675, 0.03, -0.888], [0.587, 1.35, 0.201], "6a473b", "salt", 0)
    m.panel([-0.494, 0.683, -0.683], 0.821, 1.48, [1.02, 0.9, 0.77], "lanternwall", 6)
    for i in range(9):
        y = 0.095 + i * 0.16
        m.box(
            [-0.119, y, -0.712],
            [0.062 + 0.009 * (i % 2), 0.078, 0.045],
            [0.68, 0.55, 0.53],
            "travertine",
            0,
            tile=[0.52, 0.55],
        )
    for i, j in enumerate([0.159, 0.148, 0.131, 0.127]):
        m.box([-0.134, 0.971 + i * 0.035, -0.728], [j, 0.019, j * 0.96], [0.77, 0.61, 0.55], "travertine")
    m.box([-0.04, 1.045, -0.633], [1.23, 0.047, 0.095], [0.41, 0.48, 0.64], "oak", tile=[3, 0.52])
    for x in [-0.535, -0.486]:
        m.box([x, 0.37, -0.622], [0.033, 0.765, 0.061], [0.74, 0.77, 0.81], "oak", tile=[0.6, 4])
    garden.vine(m)


def sky(m):
    m.panel([-0.064, 0.33, -2.8], 4.6, 4.6, [0.91, 0.937, 1.124], "vespers", 6)


def backdrop(m):
    sky(m)
    town(m)
    house(m)


def towel(m):
    # Uneven folds increase as the cover passes over the edge.
    u = np.linspace(0, 1, 29)
    rows = []
    tones = []
    v = []
    for h, z, t, l in [
        (0.006, -0.127, 0, 0.61),
        (0.008, -0.04, 0.13, 0.86),
        (0.008, 0.052, 0.29, 0.87),
        (0.008, 0.122, 0.41, 0.82),
        (0.007, 0.161, 0.47, 1.06),
        (-0.005, 0.176, 0.495, 1),
        (-0.044, 0.181, 0.55, 0.92),
        (-0.102, 0.177, 0.64, 0.84),
        (-0.168, 0.174, 0.75, 0.98),
        (-0.24, 0.176, 0.87, 1),
        (-0.286, 0.175, 0.94, 0.83),
        (-0.319, 0.177, 0.995, 1),
    ]:
        fall = soft((t - 0.47) / 0.32)
        x = 0.012 + 0.371 * u + fall * (0.017 * np.sin(u * 4.3) - 0.023)
        y = h + fall * (0.018 * np.sin(6 * u + 1) - 0.032 * u) + 0.002 * np.sin(u * 24 + 4 * t)
        fold = (
            0.62 * np.sin(24 * u + 4 * t) + 0.45 * np.cos(39 * u + 2 * t) + 0.38 * np.sin(65 * u + 6 * t)
        )
        depth = z + (0.0015 + 0.010 * fall) * fold
        q = np.stack([x, y, depth], 1)
        rows.append(q)
        v.append(t)
        ao = (
            1
            - 0.42 * gauss((x - 0.19) / 0.115) * gauss((z - 0.011) / 0.096) * gauss(h / 0.04)
            - 0.54 * gauss((x - 0.138) / 0.071) * gauss((z - 0.128) / 0.039) * gauss(h / 0.03)
        )
        tones.append(l * ao * (1 + (0.063 + fall * 0.19) * fold))
    m.grid(rows, shade([0.705, 0.776, 0.86], tones), "woven", 0, uv=cloth(len(rows), 28, v), flip=True)
    for i, p in enumerate(rows[-1]):
        d = 0.026 + 0.007 * sin(i * 27)
        m.rod(
            [p, p + [0.001, -0.009, 0.002], p + [0.001, -d, 0.001]],
            [0.002, 0.0025, 0.004],
            [1.09, 0.93, 0.69],
            "twill",
            N=5,
        )


def coping(m):
    m.box([0, -0.373, 0], [1, 0.29, 0.132], [0.54, 0.467, 0.48], "travertine", 0, tile=[6, 2])
    for i in range(-4, 5):
        x = i * 0.124
        m.panel([x, -0.163, 0.134], 0.124, 0.124, [0.635, 0.595, 0.62], "faience")
    for h, y, d, k in [
        (0.014, -0.096, 0.145, 0.49),
        (0.012, -0.229, 0.141, 0.56),
        (0.015, -0.244, 0.152, 0.77),
        (0.019, -0.068, 0.159, 0.72),
    ]:
        m.box([0, y, 0], [1, h, d], [k, k * 0.9, k * 0.86], "travertine", 0, tile=[5, 0.16])
    for x in [-0.49, -0.13, 0.23, 0.59]:
        m.box([x, -0.029, 0], [0.1796, 0.029, 0.169], [0.8, 0.77, 0.73], "travertine", 0, tile=[1, 0.25])
        # Worn sandstone darkens under the elbow and the overhanging watch.
        v, u = np.indices((13, 16)) / np.array([12, 15])[:, None, None]
        px, pz = x + 0.359 * (u - 0.5), 0.337 * (v - 0.5)
        patch = np.stack([px, px * 0 + 0.0001, pz], -1)
        wear = (
            1
            - 0.55 * gauss((px + 0.213) / 0.145) * gauss((pz - 0.04 - 0.55 * (px + 0.21)) / 0.059)
            - 0.35 * gauss((px + 0.085) / 0.062) * gauss((pz - 0.14) / 0.062)
        )
        m.grid(patch, shade([0.84, 0.752, 0.675], wear), "travertine", 0, flip=True)
        h, u = np.indices((4, 16)) / np.array([3, 15])[:, None, None]
        px = x + 0.359 * (u - 0.5)
        stone = np.stack([px, -0.058 * h, px * 0 + 0.1691], -1)
        wear = (1 - 0.31 * gauss((px + 0.049) / 0.066)) * (1 - 0.16 * h)
        m.grid(
            stone,
            shade([0.77, 0.684, 0.637], wear),
            "travertine",
            0,
            flip=True,
            uv=np.stack([u, h * 0.25], -1),
        )
    towel(m)


def balcony_lamp(m):
    with m.at([-0.345, 0.697, -0.47], rot(0, -3)):
        lamp(m)


@lru_cache(None)
def objects():
    b = Batch()
    m = Artwork(b)
    coping(m)
    balcony_lamp(m)
    garden.planter(m)
    return b.parts


def balcony(m, f):
    # Reuse static geometry in the actor batch, including its shadow pass.
    for (t, mode), (arrays, indices, count) in objects().items():
        lst = m.b.parts.setdefault((t, mode), [[], [], 0])
        lst[0].extend(arrays)
        lst[1].extend([a + lst[2] for a in indices])
        lst[2] += count
