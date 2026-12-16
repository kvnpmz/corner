"""A small ferry saloon. All camera and actor coordinates are in metres."""

from model import A, O, Z, np, pi, ry
from motion import CUT, mug, smooth


def camera(t, a, close=False, angle=0):
    H = a["H"]
    if close:
        aim = H + [0, -0.116, -0.032]
        return aim + ry(angle) @ A([-0.08, 0.067, 1.20]), aim, (51 if close == "wide" else 36)
    if t < CUT:
        # Track the body's forward travel without inheriting footfalls.
        z = 0.515 * (t / 0.55 - 5)
        return A([-1.81 + 0.24 * t, 1.06, 2.38 + z]), A([0, 0.93, z + 0.055]), 43.8 + 1.6 * t
    if t < 5.94:
        u = smooth(t, CUT, 5.94)
        return A([0.104 - 0.184 * u, 1.67, 1.51 - 0.18 * u]), A([0.018, 1.604, 0.04]), 33
    if t < 8.44:
        u = smooth(t, 6.12, 7.85)
        return (
            A([-1.75, 1.16 + 0.2 * u, 2.64 - 0.55 * u]),
            A([0.067, 0.925 - 0.202 * u, -0.045]),
            41.5 - 2 * u,
        )
    u = smooth(t, 10.26, 12.37)
    return (
        A([0.61 - 0.37 * u, 1.51 - 0.21 * u, 1.81 - 0.48 * u]),
        A([0.212 - 0.22 * u, 1.01 + 0.157 * u, -0.067]),
        37.5 - 7.5 * u,
    )


def wood(m, p, size, c="75412b", tex="elm", scale=1.5, **kwargs):
    m.box(p, size, c, tex, scale=scale, spec=-3, **kwargs)


def window(m, x, y, z, centre=0.52):
    # The view out of each brass-framed port is taken from Stella's gulf.
    with m.at([x, y, z]):
        a = np.arange(36) * pi / 18
        q = np.stack([np.sin(a), np.cos(a), a * 0], 1)
        p = np.vstack([[0, 0, 0.03], q * 0.348 + Z * 0.03])
        j = np.arange(1, 37)
        m.mesh(
            p,
            np.stack([j * 0, np.roll(j, -1), j], 1),
            p[:, :2] * [0.63, 0.73] + [centre, 0.46],
            "edd2bd",
            "port",
            spec=-1,
        )
        for offset, r, w, c in [
            (0.012, 0.39, 0.039, "3a2729"),
            (0.05, 0.37, 0.025, "a66c3b"),
            (0.052, 0.346, 0.012, "48302a"),
            (0.072, 0.375, 0.005, "fac480"),
        ]:
            m.tube(
                np.vstack([q, q[0]]) * r + Z * offset, w, c, "metal", 7, 0.64, -3, ref=Z, cap=False
            )
        for v in q[::3]:
            m.ball(v * 0.37 + Z * 0.078, 0.009, "fbd185", "metal", 6, 0.7, -3)


def make(m, walking):
    # One plank floor; a wainscot below limewashed plaster.
    wood(m, [0, 2.52, 0], [12, 0.09, 12], "72503e", "panel", 0.68)
    for i in range(-23, 32):
        wood(m, [0, -0.023, i * 0.189], [8, 0.046, 0.188], "8c553b", scale=1.24, ofs=(0, i * 0.353))
    for x, z, angle in [(0, -4.05 if walking else -1.32, 0), (1.73 if walking else 2.67, 0, -90)]:
        with m.at([x, 0, z], ry(angle)):
            wood(m, [0, 1.8, -0.095], [12, 3.8, 0.15], "ca9971", "plaster", 0.68)
            for i in range(-29, 30):
                wood(
                    m,
                    [i * 0.214, 0.434, 0],
                    [0.212, 0.869, 0.043],
                    "275055",
                    "panel",
                    0.74,
                    ofs=(i * 0.123, 0),
                )
            for y, h, c in [
                (0.054, 0.108, "1e353e"),
                (0.827, 0.074, "18373e"),
                (0.876, 0.038, "8c5738"),
                (0.902, 0.012, "d29658"),
                (2.35, 0.122, "583930"),
            ]:
                wood(m, [0, y, 0.031], [12, h, 0.065], c)
            for xx in (-3.82, -2.16, -0.5, 1.16, 2.82, 4.48):
                wood(m, [xx, 1.63, 0.012], [0.057, 1.44, 0.05], "895133", scale=0.28)
            if walking:
                for index, xx in enumerate((-2.99, -1.33, 0.33)):
                    windows = (0.24, 0.48, 0.75) if angle == 0 else (0.25, 0.51, 0.72)
                    window(m, xx, 1.54, 0.012, windows[index])
            elif angle == 0:
                window(m, 0.56, 1.52, 0.012)
                window(m, -1.33, 1.52, 0.012, 0.27)
    if walking:
        return
    # Teak chair with a faded blue-green cushion.
    for sx in (-1, 1):
        for sz in (-1, 1):
            h = 0.95 if sz < 0 else 0.435
            wood(
                m, [sx * 0.197, h / 2, -0.37 + 0.182 * sz], [0.044, h, 0.045], "543028", scale=0.32
            )
    for y in (0.63, 0.805, 0.914):
        wood(m, [0, y, -0.55], [0.409, 0.082, 0.043], "733a28")
    wood(m, [0, 0.396, -0.37], [0.46, 0.06, 0.432])
    wood(m, [0, 0.439, -0.37], [0.451, 0.048, 0.431], "346061", "cloth", 2.4)
    for sx in (-1, 1):
        for sz in (-1, 1):
            wood(
                m,
                [0.726 + sx * 0.351, 0.347, 0.127 + sz * 0.327],
                [0.063, 0.698, 0.064],
                "51352d",
                scale=0.32,
            )
    wood(m, [0.726, 0.667, 0.127], [0.74, 0.092, 0.715], "643925")
    wood(m, [0.726, 0.726, 0.127], [0.876, 0.05, 0.844], "8f5031")
    wood(m, [0.726, 0.742, 0.127], [0.879, 0.008, 0.847], "dfa665", "metal")
    for i in range(6):
        wood(
            m,
            [0.726, 0.758, 0.126 + (i - 2.5) * 0.141],
            [0.876, 0.016, 0.1405],
            "bd7748",
            ofs=(0.14 * i, i * 0.28),
        )


def move(m, t):
    # Cream enamel mug with a cobalt lip, handle and a dark coffee surface.
    with m.at(mug(t)):
        m.lathe(
            O,
            [(0, 0.037), (0.007, 0.048), (0.109, 0.049), (0.113, 0.045), (0.094, 0.043)],
            "dac898",
            "grain",
            24,
            0.67,
            -3,
        )
        m.lathe(
            O,
            [(0.105, 0.050), (0.114, 0.05), (0.115, 0.045), (0.111, 0.044)],
            "16424d",
            "metal",
            24,
            0.7,
            -3,
        )
        m.lathe(O, [(0.016, 0.0487), (0.021, 0.0488)], "23646e", "grain", 24, 0.6, -3)
        m.lathe(O, [(0.096, 0.045), (0.096, 0)], "472524", "grain", 24, 0.5, -3)
        a = np.linspace(0, pi, 13)
        p = np.stack([0.044 + 0.039 * np.sin(a), 0.060 + 0.036 * np.cos(a), a * 0], 1)
        m.tube(p, 0.009, "d6bf95", "grain", 8, 0.72, -3)
