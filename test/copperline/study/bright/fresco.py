"""Paint diffuse atlases. Texture sizes and wear are set in physical object space."""

import cv2 as cv
from PIL import Image
from scipy.ndimage import distance_transform_edt
import numpy as np

cv.setNumThreads(1)
rng = np.random.default_rng(860)


def crop(x):
    return np.clip(x, 0, 1)


def soft(x):
    x = crop(x)
    return (3 - 2 * x) * x * x


def g(x):
    return np.exp(-x * x)


def color(h):
    return np.array(list(bytes.fromhex(h)), float)


def mix(a, b, u):
    u = np.asarray(u)[..., None]
    return (1 - u) * a + u * b


def value(img, v):
    return img * np.asarray(v)[..., None]


def noise(n, x, y=None):
    return cv.resize(rng.standard_normal((y or x, x)).astype("f"), (n, n), interpolation=cv.INTER_CUBIC)


def patina(n):
    return (
        0.064 * noise(n, n)
        + 0.049 * noise(n, n // 3)
        + 0.039 * noise(n, n // 8)
        + 0.03 * noise(n, n // 21)
    )


def save(name, img, size=0):
    if size:
        img = cv.resize(
            img.astype("f"), (size, size) if type(size) == int else size, interpolation=cv.INTER_AREA
        )
    Image.fromarray(np.uint8(np.clip(img + 0.5, 0, 255))).save("assets/" + name + ".png")


def gray(name, n):
    im = np.asarray(Image.open("source/" + name + ".png"))
    a = cv.resize(im, (n, n), interpolation=cv.INTER_AREA).astype(float)
    return (a - a.mean()) / a.std()


def coords(n):
    y, x = np.indices((n, n))
    return (x + 0.5) / n, (y + 0.5) / n


def paint_head():
    head = np.load("source/renzo.npz")
    n = 1024
    points = head["base"][head["faces"]] * 1000
    uv = head["uv"] * n - 0.5
    loc = np.zeros((n, n, 3), np.float32)
    # Interpolate the rest-pose sculpt into its texture islands.
    for i, j, k in [(0, 1, 2), (0, 2, 3)]:
        for tri, pos in zip(uv[:, [i, j, k]], points[:, [i, j, k]]):
            X, Y = np.ceil(tri.min(0)).astype(int)
            x, y = np.floor(tri.max(0)).astype(int) + 1
            if x <= X or y <= Y:
                continue
            v, u = np.mgrid[Y:y, X:x]
            b = np.column_stack([u.ravel(), v.ravel(), np.ones(u.size)])
            try:
                rat = b @ np.linalg.inv(np.c_[tri, np.ones(3)])
            except np.linalg.LinAlgError:
                continue
            inside = rat.min(1) > -1e-5
            loc[v.ravel()[inside], u.ravel()[inside]] = rat[inside] @ pos
    pad = distance_transform_edt(np.all(loc == 0, axis=2), return_distances=False, return_indices=True)
    x0, y, z = loc[tuple(pad)].transpose(2, 0, 1)
    x = abs(x0)
    base = np.asarray(Image.open("source/skin.png"), float)[tuple(pad)]
    rng1 = noise(n, 470)
    rng2 = noise(n, 1024)
    face = (base - [205, 156, 134]) * 1.1 + [182, 116, 82]
    face = value(face, 1 + 0.048 * noise(n, 164) + 0.027 * noise(n, 75) + 0.06 * rng1 + 0.048 * rng2)

    def mark(U, V, w, h):
        return g((x - U) / w) * g((y - V) / h) * soft((z - 36) / 35)

    # Sockets, cheekbones, ear, beard shadow, cupid's bow.
    face = value(
        face,
        1
        - 0.32 * mark(31, 4, 24, 10)
        - 0.16 * mark(32, -6, 20, 6)
        - 0.15 * mark(8, -46, 14, 7)
        - 0.42 * mark(8, -49, 5, 2.3)
        - 0.13 * mark(22, -71, 6, 4)
        - 0.21 * mark(0, -85, 17, 3)
        - 0.17 * mark(48, -45 + 0.48 * (x - 42), 14, 18)
        - 0.16 * mark(58, 21, 12, 18)
        - 0.16 * g((z + 14) / 11) * soft((x - 67) / 8)
        - 0.24 * soft((-94 - y) / 28),
    )
    face *= 1.0 - (mark(42, -23, 23, 14) + mark(1, -40, 12, 13) + soft((x - 65) / 11))[..., None] * [
        0,
        0.067,
        0.094,
    ]
    face += value([26, 19, 11], mark(44, -13, 17, 4) + mark(2, -31, 5, 14) + mark(25, 26, 23, 10))
    face = value(
        face, 1 - 0.24 * mark(31, -7 + 0.009 * (x - 32) ** 2, 13, 1.1) - 0.2 * mark(30, 5, 14, 1)
    )
    face = mix(face, color("934839"), 0.44 * mark(4, -70, 21, 7))
    face = value(face, 1 - 0.52 * mark(3, -70 - 0.002 * x * x, 21, 1.2))
    # Painted taper follows the mandibular angle, with a softer band above.
    chine = -91 + np.clip((x - 25) * 0.88, 0, 35)
    chin = soft((chine + 20 - y + 2 * rng1) / 23) * soft((z + 8) / 28) * soft((153 + y) / 26)
    cheek = soft((chine + 49 - y + rng1) / 39) * soft((z + 2) / 28) * soft((156 + y) / 27)
    side = soft((x - 52) / 12) * soft((22 + 0.28 * y - z) / 9) * soft((z + 5) / 10) * soft((y + 60) / 23)
    upper = (
        soft((6.8 - abs(y + 61.3 + 0.35 * np.maximum(0, x - 10)) + 1.5 * rng2) / 5)
        * soft((30 - x) / 8)
        * soft((z - 76) / 13)
    )
    hair = np.maximum.reduce(
        [
            0.83 * chin,
            0.32 * cheek,
            side,
            upper * 0.99,
            mark(0, -83, 7, 4) * 0.75,
            mark(23, -75, 5, 9) * 0.59,
        ]
    )
    face = mix(
        face,
        value([42, 30, 26], 1 + 0.31 * rng1 + 0.29 * rng2),
        crop(hair * (1 + 0.25 * rng1 + 0.17 * rng2)),
    )
    forehead = 14.5 + 4.4 * np.sin((x - 19) * 0.081) - 0.007 * (x - 29) ** 2 + 0.9 * np.sign(x0)
    thickness = 5.2 - 0.10 * np.maximum(0, x - 24)
    brow = (
        soft((thickness - abs(y - forehead) + 0.62 * rng1) / 2)
        * soft((x - 9) / 4)
        * soft((56 - x) / 5)
        * soft((z - 46) / 18)
    )
    brow *= 1 - 0.9 * g((x0 + 40 - 0.46 * (y - 17)) / 1.35)
    face = mix(face, value([39, 24, 21], 1 + 0.27 * rng1 + 0.17 * rng2), brow)
    save("face", face, 416)


def materials():
    for name, src, n, contrast, l in [
        ("salt", "white_stucco", 160, 0.115, 1),
        ("elm", "weathered_plank_siding", 144, 0.24, 1),
        ("twill", "cotton_jersey", 80, 0.045, 0.88),
        ("pitted", "brushed_concrete", 96, 0.12, 1),
        ("peach", "cotton_jersey", 72, 0.032, 0.65),
    ]:
        a = 1 + contrast * gray(src, n) + l * patina(n)
        save(name, value([181, 180, 180], a))
    n = 128
    x, y = coords(n)
    fibre = noise(n, 103, 5)
    coarse = noise(n, 18, 3)
    lines = np.sin(x * 76 + 2.4 * np.cos(y * 4 + x * 8) + 0.6 * noise(n, 16, 4))
    save(
        "lock",
        value(
            [65, 44, 34],
            1 + 0.16 * fibre + 0.19 * coarse + 0.14 * lines + 0.8 * patina(n) - 0.17 * np.cos(6.28 * y),
        ),
    )
    pat = 0.24 * noise(n, 8, 18) + 0.18 * noise(n, 29, 33) + 0.09 * noise(n, 63) + 0.1 * noise(n, 104, 10)
    save("curl", value([51, 34, 27], 1 + pat))
    # Broad weave and the dark stitch of the selvedge.
    t = y * 8 + 0.018 * noise(n, 6, 3)
    stripe = soft((t % 1 - 0.64) * 42)
    fabric = mix(color("293554"), color("e4d3af"), stripe)
    fabric = value(
        fabric,
        1
        + 0.08 * gray("cotton_jersey", n)
        + patina(n)
        + 0.02 * np.cos(400 * x)
        - 0.14 * g((t % 1 - 0.62) / 0.025),
    )
    save("mariniere", fabric)
    n = 96
    x, y = coords(n)
    save(
        "oak",
        value(
            [157, 86, 40],
            1
            + 0.19 * noise(n, 6, 76)
            + 0.12 * noise(n, 3, 26)
            + 0.15 * np.cos(62 * y + 2.5 * np.sin(6 * y + x * 5))
            + 0.14 * noise(n, n),
        ),
    )
    save("bread", value([197, 116, 60], 1 + 0.21 * noise(n, n) + 0.1 * noise(n, 45)))
    save("fur", value([191, 182, 162], 1 + 0.09 * noise(n, 84, 29) + 0.83 * patina(n)))
    save("grain", value([200, 196, 190], 1 + patina(n)))


def tabby():
    n = 128
    x, y = coords(n)
    f = noise(n, 42)
    grain = patina(n) + 0.058 * noise(n, n, 39)
    # u measured from muzzle, v from the chin.
    a = abs(x - 0.5) * 6.283 + 0.03 * f
    w = crop(1.28 - 0.23 * a) * 0.86
    base = value(color("d87b32"), w + 0.13 + 0.12 * noise(n, 12) + grain)
    marks = np.zeros_like(a)
    for i in range(4):
        marks += g((a - 0.11 - 0.24 * i - 0.18 * np.sin(5 * y + 2 * i) - 0.38 * (1 - y)) / 0.073) * soft(
            (y - 0.595 + 0.1 * np.cos(18 * a)) / 0.16
        )
    for i in range(3):
        marks += (
            0.95
            * g((y - 0.19 - 0.138 * i - 0.138 * (a - 0.6) - 0.02 * np.cos(7 * a)) / 0.038)
            * soft((a - 0.44) / 0.68)
        )
    base = mix(base, value(color("78381c"), 1 + grain), crop(0.89 * marks))
    base = value(
        base,
        1
        - 0.54 * g((a - 0.36) / 0.23) * g((y - 0.53) / 0.108)
        + 0.24 * g((a - 0.35) / 0.23) * g((y - 0.66) / 0.06),
    )
    base = mix(
        base,
        value(color("f7e0be"), 1 + grain),
        soft((0.258 + 0.175 * g(a / 0.29) + 0.176 * g(a / 0.086) - y + 0.02 * f) / 0.074)
        * soft((1.36 - a) / 0.49),
    )
    save("tabby", base, 96)
    v = a + 0.16 * noise(n, 7)
    stripes = crop(0.3 + 0.7 * np.sin(y * 32 + np.cos(3 * v + y * 9) * 1.95))
    base = mix(value(color("ce702b"), 1 + grain), value(color("813719"), 1 + grain), stripes * 0.83)
    bib = soft((0.28 + 0.64 * soft((y - 0.28) / 0.4) + 0.21 * np.cos(y * 7) - v) / 0.31)
    save("bib", mix(base, value(color("f4ddb7"), 0.95 + grain), bib), 96)
    ring = soft((np.sin(y * 39 + 0.33 * np.sin(x * 12) + 0.16 * f) - 0.28) * 3)
    save("rings", value(mix(color("d68034"), color("823819"), ring), 1 + grain), 64)
    stripe = soft((np.cos(y * 32 + 0.68 * np.sin(6 * x) + 0.21 * f) - 0.23) * 2)
    orange = mix(color("df863f"), color("944019"), stripe * 0.87)
    leg = mix(orange, color("f1debc"), soft((y - 0.63 + 0.03 * f - 0.055 * np.cos(13 * x)) / 0.079))
    save("leg", value(leg, 1 + grain), (48, 69))


def textiles():
    # Ragusa bedcover. Rows of stepped lozenges over a hand-spun field.
    n = 256
    x, y = coords(n)
    a = (
        1
        + patina(n) * 1.4
        + 0.045 * noise(n, 172, 38)
        + 0.05 * noise(n, 45, 146)
        + 0.14 * gray("cotton_jersey", n)
    )
    x = x + 0.002 * noise(n, 16)
    y = y + 0.001 * noise(n, 21)
    fabric = mix(color("193e48"), color("296366"), 0.5 + 0.17 * noise(n, 6))
    for u, w, c in [
        (0, 0.036, "d8b988"),
        (0.04, 0.006, "a5552c"),
        (0.06, 0.008, "edcf88"),
        (0.116, 0.044, "942c1a"),
        (0.166, 0.007, "d49143"),
        (0.185, 0.006, "f6c578"),
        (0.475, 0.028, "182c3a"),
        (0.432, 0.009, "f9cd76"),
        (0.406, 0.005, "d19045"),
        (0.322, 0.037, "8d3025"),
        (0.37, 0.005, "edb46b"),
        (0.278, 0.006, "edb46b"),
    ]:
        fabric[abs(abs(y - 0.5) - u) < w] = color(c)
    for u, s, h, k in [
        (0.22, 7, 0.089, 0.07),
        (0.5, 9, 0.071, 0.053),
        (0.72, 6, 0.094, 0.088),
        (0.91, 13, 0.048, 0.042),
    ]:
        band = abs(((x * s) % 1) - 0.5) * 2 + abs(y - u) / h
        for z, c in [
            (1.1, "dbac61"),
            (0.94, "592930"),
            (0.76, "e4bf83"),
            (0.55, "1d393e"),
            (0.28, "da9450"),
        ]:
            fabric[band < z] = color(c)
    fabric[(abs(abs(y - 0.5) - 0.115) < 0.023) & (((x * 32) % 1) < 0.51)] = color("f1b05a")
    save("woven", value(fabric, a), 144)
    # Stone and clay, hard fissures, little dark pinholes, softened edges.
    n = 128
    x, y = coords(n)
    erosion = gray("brushed_concrete", n) * 0.11 + patina(n)
    pits = soft((noise(n, 112) - 1.6) * 2) + 0.4 * soft((noise(n, 48) - 1.6) * 3)
    save(
        "travertine",
        value(color("cbac8b"), 1 + erosion - 0.27 * pits + 0.068 * np.cos(49 * y + noise(n, 5))),
    )
    save("terra", value(color("b25332"), 1 + erosion + 0.08 * noise(n, 3, 64) - 0.16 * pits))
    # A four-petal cobalt and honey tile.
    r = np.hypot(x - 0.5, y - 0.5)
    k = np.arctan2(y - 0.5, x - 0.5)
    tile = np.tile(color("f3e3c6"), (n, n, 1))
    for rad, c in [
        (0.67, "214368"),
        (0.56, "c99439"),
        (0.53, "e5d9be"),
        (0.46, "213855"),
        (0.427, "e4ca9d"),
        (0.388, "2c5469"),
    ]:
        tile[r < rad] = color(c)
    for i in range(4):
        u = k - i * np.pi / 2
        p = ((r * np.cos(u) - 0.23) / 0.185) ** 2 + ((r * np.sin(u)) / 0.087) ** 2
        tile[p < 1] = color("f5db9d")
        tile[p < 0.46] = color("c37333")
    tile[r < 0.136] = color("efe2be")
    tile[r < 0.078] = color("26344c")
    tile[np.maximum(abs(x - 0.5), abs(y - 0.5)) > 0.484] = color("594433")
    save("faience", value(tile, 0.86 + erosion), 48)


def skyline():
    n = 512
    x, y = coords(n)
    # Backcloth is 4.6 m across. Horizon at v=.54.
    sky = mix(color("101034"), color("424689"), soft((y + 0.031) * 1.99))
    sky = mix(sky, color("cf7781"), soft((y - 0.356) / 0.21))
    sky = mix(sky, color("ed9a68"), soft((y - 0.496) / 0.075))
    cloud = soft(0.33 * noise(n, 5, 28) + 0.17 * noise(n, 16, 66) + 0.095 * noise(n, 59, 104) - 0.13)
    sky = mix(sky, color("292651"), cloud * 0.66)
    for i in range(400):
        a, b = rng.integers([2, 0], [510, 254])
        sky[b, a] += np.array([123, 120, 114]) * rng.uniform(0.39, 1.25)
    # Lunar maria in the diffuse. Bloom is painted into the sky only.
    r = np.hypot(x - 0.6, y - 0.287)
    sky += value(color("b4b1dd"), 0.24 * g(r / 0.047) + 0.46 * g(r / 0.021))
    moon = value(color("fff6dc"), 1 - 0.06 * noise(n, 113) - 0.08 * noise(n, 219))
    sky = mix(sky, moon, soft((0.015 - r) / 0.0025))
    # Distant Tyrrhenian sea.
    sea = mix(color("313666"), color("122039"), soft((y - 0.54) * 7))
    ripples = 0.24 * noise(n, 25, 240) + 0.27 * noise(n, 75, 391)
    sea += value(color("ffba8e"), soft((0.53 - y) * 8 + 1 + 2 * ripples) * g((x - 0.6) / 0.14) * 0.82)
    sky[y > 0.54] = sea[y > 0.54]
    save("vespers", value(sky, 1 + 0.029 * noise(n, n) + 0.036 * noise(n, 125)))
    x, y = coords(128)
    wall = (
        gray("white_stucco", 128) * 0.12
        + gray("brushed_concrete", 128) * 0.12
        + 0.18 * noise(128, 7, 3)
        + patina(128)
    )
    save("lime", value(color("d9a16c"), 0.85 + wall))
    halo = np.hypot((x - 0.5) * 1.2, (y - 0.5))
    save(
        "lanternwall",
        value(color("8b573d"), 1 + wall)
        + value(color("ff9930"), 0.56 * g(halo / 0.39) + 0.54 * g(halo / 0.187)),
    )
    save(
        "glass",
        value(color("ffb832"), 0.83 + 0.065 * noise(128, 52) + 0.063 * noise(128, 16))
        + value(color("ffde99"), 0.91 * g(halo / 0.345) + 0.28 * g(halo / 0.57)),
        48,
    )


def garden():
    n = 128
    x, y = coords(n)
    a = np.arctan2(x - 0.5, y - 0.5)
    for name, w, hue in [("ivy", 0.4, "718034"), ("roseleaf", 0.45, "576028")]:
        d = abs(x - 0.5)
        r = np.hypot(x - 0.5, y - 0.5)
        vein = (
            g(d / 0.011)
            + g(((y - 0.26 + d * 0.65 + 0.04 * np.cos(y * 10)) % 0.168 - 0.084) / 0.008) * 0.67
        )
        width = w * (np.sin(np.pi * y**0.71)) ** 0.89
        if name == "ivy":
            width *= 0.96 + 0.21 * np.cos(5 * a) + 0.061 * np.sin(y * 102)
        else:
            width = w * (1 + 0.066 * np.cos(9 * a) + 0.025 * np.sin(37 * a))
        mask = (d < width) if name == "ivy" else (r < width)
        v = (
            0.74
            + 0.21 * np.sign(x - 0.5)
            + 0.26 * vein
            + 0.18 * noise(n, 8)
            + 0.15 * noise(n, 43)
            + 0.24 * y
        )
        if name != "ivy":
            v += 0.35 * np.cos(23 * r + np.cos(5 * a)) + 0.35 * (r > 0.38)
        save(name, np.dstack([value(color(hue), v), 255 * mask]), 40)
    x = x - 0.5
    y = y - 0.5
    a = np.arctan2(y, x)
    d = np.hypot(y, x)
    r = 0.397 + 0.084 * np.cos(5 * a) + 0.022 * np.cos(15 * a) + 0.01 * noise(n, 21)
    h = (
        0.88
        + 0.14 * np.cos(5 * a)
        + 0.18 * np.cos(27 * a) * d
        + 0.07 * noise(n, 36)
        + 0.16 * g((d - 0.37) / 0.07)
    )
    c = value(color("ec4966"), h)
    c = mix(c, color("8c1834"), soft((0.241 - d + 0.05 * np.cos(17 * a)) / 0.157))
    c = mix(c, color("ffbd58"), soft((0.078 - d + 0.016 * np.cos(6 * a)) / 0.023))
    save("petals", np.dstack([c, 255 * (d < r)]), 36)


if __name__ == "__main__":
    paint_head()
    materials()
    rng = np.random.default_rng(860)
    tabby()
    rng = np.random.default_rng(860)
    textiles()
    skyline()
    rng = np.random.default_rng(860)
    garden()
