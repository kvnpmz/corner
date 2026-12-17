"""Diffuse art. Most maps are greyscale paint that the mesh tints."""

import cv2 as cv
from PIL import Image, ImageDraw, ImageFont

from model import Rng, data, ease, mix, np, pi, sat

cv.setNumThreads(1)
rng = Rng(520)


def resize(a, w, h=None, inter=cv.INTER_LINEAR):
    return cv.resize(a, (w, h or w), interpolation=inter)


def noise(n, w, h=None):
    return resize(rng.standard_normal((h or w, w)).astype("f"), n)


def mono(a):
    return np.clip(a, 0.08, 1.85)[:, :, None] * np.ones(3)


def gray(name, n):
    a = resize(np.float32(Image.open(data / (name + ".png"))), n, inter=cv.INTER_AREA)
    return (a - a.mean()) / a.std()


def aged(n):
    return noise(n, 6) * 0.05 + noise(n, 22) * 0.055 + noise(n, n) * 0.06


def face():
    a = np.float32(Image.open(data / "skin.png")) / 255
    h = np.load(data / "head.npz")
    p = h["p"][h["f"]] * 1000
    uv = np.round((h["uv"] * [1, -1] + [0, 1]) * 768 - 0.5).astype("i")
    xyz = np.zeros((768, 768, 3), np.float32)
    for f, v in zip(uv, p):
        cv.fillConvexPoly(xyz, f, tuple(v.mean(0)))
    mask = np.any(xyz != 0, axis=2).astype("f")
    # Extend the jaw colour past the UV border before filtering down to game resolution.
    for j in range(4):
        blur = cv.blur(xyz, (3, 3)) / np.maximum(1e-6, cv.blur(mask, (3, 3)))[:, :, None]
        xyz[mask == 0] = blur[mask == 0]
        mask = cv.dilate(mask, np.ones((3, 3), "uint8"))
    x, y, z = cv.GaussianBlur(xyz, (5, 5), 0.9).transpose(2, 0, 1)
    x = abs(x)

    def spot(x0, y0, w, h):
        return np.exp(-(((x - x0) / w) ** 2) - ((y - y0) / h) ** 2) * ease((z - 30) / 30)

    t = noise(768, 290)
    s = noise(768, 768)
    a = (a - [0.81, 0.62, 0.53]) * 1.22 + [0.815, 0.565, 0.405]
    a *= 1 + (0.045 * t + 0.025 * s + 0.05 * noise(768, 95))[:, :, None]
    a *= 1 - 0.24 * spot(32, 1, 24, 12)[:, :, None] - 0.13 * spot(32, 9, 21, 5)[:, :, None]
    a *= 1 - 0.31 * spot(10, -49, 7, 3)[:, :, None] - 0.38 * spot(14, -71, 19, 2.5)[:, :, None]
    a *= 1 - 0.17 * spot(0, -82, 16, 5)[:, :, None]
    a *= 1 - (spot(42, -21, 24, 17) + spot(2, -39, 16, 12))[:, :, None] * [0, 0.14, 0.17]
    brow = (
        ease(
            (
                4.8
                + (x < 31) * 0.55
                - abs(y - 13 - 3.4 * np.sin((x - 15) * 0.081))
                - 0.0045 * (x - 26) ** 2
                + t * 0.43
            )
            / 2
        )
        * ease((x - 9) / 4)
        * ease((56 - x) / 7)
        * ease((z - 45) / 15)
    )
    side = ease((x - 55) / 9) * ease((z - 9) / 6) * ease((y + 62) / 14) * ease((38 - z + y * 0.45) / 6)
    jaw = (
        ease((-76 + np.clip((x - 23) * 0.92, 0, 37) - y + t * 3) / 12)
        * ease((z + 25) / 30)
        * ease((y + 144) / 22)
    )
    moust = (
        ease((8 - abs(y + 60 + np.maximum(0, x - 11) * 0.44) + s * 2) / 4)
        * ease((32 - x) / 6)
        * ease((z - 70) / 12)
    )
    beard = np.maximum.reduce([side, jaw, moust, spot(24, -76, 6, 12), spot(0, -83, 12, 10)])
    beard = np.maximum(beard, ease((y + 25) / 17) * ease((4 - z) / 12))
    dark = np.clip(0.74 + t * 0.13 + s * 0.11, 0.4, 1.1)[:, :, None] * [0.255, 0.176, 0.13]
    a = mix(a, dark, sat(np.maximum(brow, beard))[:, :, None])
    return resize(a, 424, inter=cv.INTER_AREA)


def plaid():
    n = 128
    y, x = np.indices((n, n))
    a = (
        np.array([0.87, 0.19, 0.115])
        * (1 - 0.46 * ((x // 32) % 2)[:, :, None])
        * (1 - 0.46 * ((y // 32) % 2)[:, :, None])
    )
    a += (((x % 32 == 12) | (y % 32 == 12))[:, :, None]) * [0.32, 0.28, 0.18]
    a *= 1 - 0.42 * ((abs(x % 64 - 29) < 3) | (abs(y % 64 - 29) < 3))[:, :, None]
    return a * (1 + aged(n)[:, :, None])


def badge():
    im = Image.new("RGB", (108, 58), "#3c3630")
    g = ImageDraw.Draw(im)
    g.rounded_rectangle((2, 2, 105, 55), 5, fill="#e3c797", outline="#a28c65", width=2)
    g.polygon([(22, 28), (43, 10), (49, 16), (61, 6), (84, 28)], fill="#974124")
    g.polygon([(50, 19), (61, 6), (69, 15), (60, 12), (58, 16), (55, 15)], fill="#fff2cf")
    g.text(
        (54, 41),
        "NORTH",
        font=ImageFont.truetype(str(data / "DejaVuSans-Bold.ttf"), 22),
        anchor="mm",
        fill="#43352d",
    )
    return np.float32(im) / 255.0


def pine():
    im = Image.new("RGB", (100, 100), "#f1e8cc")
    g = ImageDraw.Draw(im)
    for x, y, h in [(27, 78, 40), (71, 78, 35), (50, 80, 62)]:
        for j in range(3):
            b = y - h * (0.45 - 0.2 * j)
            w = h * (0.16 + 0.045 * j)
            g.polygon([(x - w, b), (x, b - h * 0.43), (x + w, b)], fill="#20453c")
        g.rectangle((x - 2, y - 10, x + 2, y), fill="#20453c")
    return np.float32(im) / 255.0


def make():
    m = {
        "grain": mono(1 + aged(64) * 0.66),
        "skin": face(),
        "plaid": plaid(),
        "badge": badge(),
        "pine": pine(),
    }
    for name, src, n, contrast in [
        ("planks", "weathered_plank_siding", 196, 0.21),
        ("canvas", "cotton_jersey", 96, 0.075),
        ("stucco", "white_stucco", 160, 0.095),
        ("iron", "brushed_concrete", 72, 0.08),
    ]:
        m[name] = mono(1 + gray(src, n) * contrast + aged(n))
    n = 128
    y, x = np.indices((n, n))
    w = noise(n, 5, 84)
    s = noise(n, 16, 120)
    v = noise(n, 8)
    m["walnut"] = mono(
        1
        + 0.16 * w
        + 0.09 * s
        + 1.03 * aged(n)
        + 0.08 * v
        + 0.065 * np.cos(y * 0.34 + v * 2 + w * 0.45)
        + 0.06 * noise(n, n)
    )
    m["canvas"] = m["canvas"] ** 1.23
    m["rib"] = mono(1 + aged(n) + 0.16 * np.cos(x * pi * 0.5))
    m["bread"] = mono(0.96 + aged(n) + 0.12 * noise(n, n) + 0.13 * noise(n, 48))
    m["leather"] = mono(1 + aged(n) + 0.055 * noise(n, 46) + 0.06 * noise(n, 14))
    m["flat"] = np.ones((2, 2, 3))
    return m
