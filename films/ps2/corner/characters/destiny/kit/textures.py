"""textures.py - small tiling textures for the backyard still, written to media/tex/.

Low resolution on purpose (64-256 px): the refstyle6 look is crisp, readable, chunky texels.

usage: python3 kit/textures.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "media", "tex")
rng = np.random.default_rng(3)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def noise(n, scale, seed):
    """Tileable value noise: random grid, bicubic up-sampled with wrap."""
    r = np.random.default_rng(seed).random((scale, scale))
    big = np.tile(r, (3, 3))
    im = Image.fromarray((big * 255).astype(np.uint8)).resize((n * 3, n * 3), Image.BICUBIC)
    return np.asarray(im, float)[n:2 * n, n:2 * n] / 255


def save(name, a):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))


def lawn():
    n = 128
    base = hexc("#4f8a2e")
    a = np.tile(base, (n, n, 1))
    blades = rng.random((n, n))
    a *= (0.78 + 0.35 * blades)[..., None]
    a *= (0.9 + 0.2 * noise(n, 6, 1))[..., None]
    stripe = (np.arange(n) // (n // 2)) % 2
    a *= np.where(stripe[None, :, None] == 1, 1.08, 0.92)
    a[..., 2] *= 0.85
    save("lawn", a)


def hedge():
    n = 128
    a = np.tile(hexc("#2f5a1f"), (n, n, 1)) * 0.75
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    greens = ["#3d6b26", "#4a7d2d", "#5b8f35", "#6fa13f", "#335e22", "#84b04c"]
    for _ in range(900):
        x, y = rng.integers(-6, n + 6, 2)
        r = rng.integers(3, 7)
        c = greens[rng.integers(len(greens))]
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                d.ellipse([x + ox - r, y + oy - r * 0.6, x + ox + r, y + oy + r * 0.6], fill=c)
    a = np.asarray(im, float)
    a *= (0.75 + 0.45 * noise(n, 5, 2))[..., None]
    save("hedge", a)


def siding():
    n = 128
    a = np.tile(hexc("#d8d1c2"), (n, n, 1))
    board = 16
    y = np.arange(n) % board
    shade = 0.9 + 0.12 * (y / board)
    a *= shade[:, None, None]
    a[y == 0] *= 0.7
    a[y == 1] *= 0.85
    a *= (0.95 + 0.08 * rng.random((n, n)))[..., None]
    save("siding", a)


def stone():
    n = 128
    a = np.tile(hexc("#a8a6a0"), (n, n, 1))
    a *= (0.82 + 0.3 * rng.random((n, n)))[..., None]
    a *= (0.9 + 0.18 * noise(n, 8, 4))[..., None]
    save("stone", a)


def slats():
    n = 64
    a = np.tile(hexc("#ebe8e1"), (n, n, 1))
    x = np.arange(n) % 16
    a[:, x == 0] *= 0.72
    a[:, x == 1] *= 0.88
    a *= (0.96 + 0.06 * rng.random((n, n)))[..., None]
    save("slats", a)


def diploma():
    w, h = 192, 136
    im = Image.new("RGB", (w, h), "#f1ead8")
    d = ImageDraw.Draw(im)
    d.rectangle([4, 4, w - 5, h - 5], outline="#b9a77a", width=2)
    d.rectangle([9, 9, w - 10, h - 10], outline="#cdbf98", width=1)
    f = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf", 13)
    d.text((w / 2, 24), "Certificate of Completion", font=f, fill="#3a3326", anchor="mm")
    for i, ww in enumerate([120, 140, 100, 130, 90]):
        y = 46 + i * 11
        d.line([(w - ww) / 2, y, (w + ww) / 2, y], fill="#8c8270", width=1)
    d.ellipse([w / 2 - 11, h - 38, w / 2 + 11, h - 16], fill="#c9a640", outline="#9c7d26")
    save_im = im.resize((w * 2, h * 2), Image.NEAREST)
    save_im.save(os.path.join(OUT, "diploma.png"))


def sky():
    w, h = 16, 256
    t = np.linspace(0, 1, h)[:, None, None]
    a = hexc("#5f97d8") * (1 - t) + hexc("#b9d4ee") * t
    save("sky", np.tile(a, (1, w, 1)))


def sunset():
    """The view through the diner window: low sun, autumn trees, a field."""
    w, h = 512, 256
    t = np.linspace(0, 1, h)[:, None, None]
    sky = hexc("#f7d58a") * (1 - t) ** 0.6 + hexc("#e98a3a") * (1 - (1 - t) ** 0.6)
    sky = sky * (t < 0.62) + hexc("#e7a24f") * (t >= 0.62)
    a = np.tile(sky, (1, w, 1))
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.ellipse([300, 60, 380, 140], fill="#fff2c4")
    autumn = ["#c8621d", "#d98b2b", "#a94418", "#e2a43a", "#7d3a14", "#b9752a"]
    for _ in range(140):
        x = rng.integers(0, w)
        y = int(150 + rng.integers(-28, 10))
        r = int(rng.integers(10, 26))
        d.ellipse([x - r, y - r, x + r, y + r * 0.8], fill=autumn[rng.integers(len(autumn))])
    d.rectangle([0, 162, w, h], fill="#b98a3c")
    for i in range(0, w, 7):
        d.line([i, 162, i - 20, h], fill="#a57a33")
    d.rectangle([40, 120, 120, 168], fill="#9e2a22")
    d.polygon([(34, 122), (80, 96), (126, 122)], fill="#6b5a4e")
    im = im.filter(ImageFilter.GaussianBlur(1.6))
    im.save(os.path.join(OUT, "sunset.png"))


def vinyl():
    n = 128
    a = np.tile(hexc("#b31f27"), (n, n, 1))
    x = np.arange(n) % 32
    a *= (0.78 + 0.3 * np.sin(np.pi * x / 32))[None, :, None]
    a *= (0.95 + 0.06 * rng.random((n, n)))[..., None]
    save("vinyl", a)


def checker():
    n = 128
    u, v = np.meshgrid(np.arange(n), np.arange(n))
    c = ((u // 32 + v // 32) % 2)[..., None]
    a = np.where(c, hexc("#ece6d8"), hexc("#1d1b1a")).astype(float)
    a *= (0.92 + 0.1 * rng.random((n, n)))[..., None]
    save("checker", a)


def formica():
    n = 128
    a = np.tile(hexc("#efe9de"), (n, n, 1))
    speck = rng.random((n, n)) > 0.97
    a[speck] = hexc("#9db3c2")
    a *= (0.96 + 0.05 * rng.random((n, n)))[..., None]
    save("formica", a)


def panel():
    n = 128
    a = np.tile(hexc("#6a3f22"), (n, n, 1))
    x = np.arange(n) % 16
    a[:, x == 0] *= 0.55
    a *= (0.85 + 0.25 * noise(n, 12, 9))[..., None]
    grain = np.sin(np.arange(n)[None, :] * 0.9 + noise(n, 4, 5) * 8)
    a *= (0.94 + 0.06 * grain)[..., None]
    save("panel", a)


def cream_wall():
    n = 128
    a = np.tile(hexc("#e7d7b6"), (n, n, 1))
    a *= (0.93 + 0.1 * noise(n, 6, 7))[..., None]
    save("cream_wall", a)


def bun():
    n = 64
    a = np.tile(hexc("#c27a35"), (n, n, 1))
    a *= (0.9 + 0.15 * noise(n, 5, 8))[..., None]
    seeds = rng.random((n, n)) > 0.985
    a[seeds] = hexc("#f2e6c4")
    save("bun", a)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (lawn, hedge, siding, stone, slats, diploma, sky, sunset, vinyl, checker, formica, panel, cream_wall, bun):
        f()
    print("textures:", sorted(os.listdir(OUT)))
