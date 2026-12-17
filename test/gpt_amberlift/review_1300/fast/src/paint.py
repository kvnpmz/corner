"""Diffuse art. Most maps are greyscale paint that the mesh tints."""

import cv2 as cv
from PIL import Image, ImageDraw, ImageFont

from model import Rng, data, np, pi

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
    import json

    rng.bit_generator.state = json.loads((data / "paint_state.json").read_text())
    return np.float32(Image.open(data / "face.png")) * (2.0 / 255.0)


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
