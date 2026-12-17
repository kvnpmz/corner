"""Material inputs. Each map has its own texel density in scene space."""

import cv2 as cv
from model import data, A, np, Rng, col
from PIL import Image, ImageDraw, ImageFont

cv.setNumThreads(1)


def read(name):
    return A(Image.open(data / (name + ".png")).convert("RGB"), dtype="f") / 255.0


def size(im, w, h=None):
    return cv.resize(im, (w, h or w), interpolation=cv.INTER_AREA)


def library():
    rng = Rng(1138)

    def wash(w, h=None, l=0.065):
        h = h or w
        field = lambda f: cv.resize(
            rng.standard_normal((h // f, w // f), dtype="f"), (w, h), interpolation=cv.INTER_LINEAR
        )
        return 1 + l * (field(1) + 0.7 * field(3) + 0.38 * field(7))[:, :, None]

    def mineral(s, n, amt):
        a = size(read(s), n)
        return (1 + amt * (a - a.mean()) / a.std()) * wash(n, l=0.05)

    co = read("oil")
    maps = {
        "grain": wash(64, l=0.074) * np.ones(3),
        "flesh": mineral("cotton_jersey", 56, 0.029),
        "metal": mineral("brushed_concrete", 96, 0.104),
        "elm": mineral("weathered_plank_siding", 144, 0.208),
        "cloth": mineral("cotton_jersey", 88, 0.069),
        "rib": mineral("cotton_jersey", 64, 0.069)
        * (1 + 0.18 * np.cos(np.arange(64) * np.pi * 0.5))[None, :, None],
        "flat": np.ones((2, 2, 3)),
        "port": size(read("gulf"), 768, 512),
        "sleeve": size(co[633:1248, 634:1249], 65) * wash(65, l=0.086),
        "shell": size(co[627:1254, :627], 101) * wash(101, l=0.084),
        "locks": size(co[:619, 632:1249], 66) * wash(66, l=0.13),
        "head": size(read("base"), 500),
        "curl": read("curl"),
        "twill": read("twill"),
        "paint": size(co[:627, :627], 122) * wash(122, l=0.047),
    }
    # Carved and weather-beaten lettering runs continuously over the planks.
    n = 1200
    base = Image.new("RGB", (n, 600), "#1d404a")
    d = ImageDraw.Draw(base)
    gold = "#eac47c"
    font = ImageFont.truetype(str(data / "DejaVuSerif-Bold.ttf"), 108)
    for j, b in enumerate("STELLA"):
        x = 594 + 99 * (j - 2.5)
        for offset, color in [(6, "#112b34"), (0, gold)]:
            d.text((x, 224 + offset), b, font=font, anchor="mm", fill=color)
    for x in [235, 965]:
        pts = []
        for i in range(16):
            a = i * np.pi / 8
            r = 12 if i % 2 else (26 if i % 4 else 43)
            pts.append((x + r * np.sin(a), 222 + r * np.cos(a)))
        d.polygon(pts, fill=gold)
    for y, thick in [(94, 9), (111, 3), (329, 4), (342, 9)]:
        d.line([0, y, n, y], fill="#cf954f", width=thick)
    for j in [-1, 1]:
        d.polygon([(600 + j * 333, 111), (600 + j * 238, 111), (600 + j * 318, 129)], fill=gold)
        d.polygon([(600 + j * 333, 329), (600 + j * 238, 329), (600 + j * 318, 311)], fill=gold)
    color = size(A(base).astype("f") / 255, 246, 123)
    fleck = mineral("brushed_concrete", 246, 0.079)[:123]
    wood = mineral("weathered_plank_siding", 246, 0.16)[:123]
    trim = (wood[:, :, 0] + fleck[:, :, 0]) > 2.32
    color[trim] = color[trim] * 0.52 + col("60513a") * 0.48
    maps["stella"] = color * wood * fleck
    h, w = np.mgrid[0:32, 0:40]
    maps["rope"] = (
        (1 + 0.26 * np.sin((w / 10.0 + h / 8.0) * np.pi * 2))[:, :, None]
        * wash(40, 32, l=0.12)
        * np.ones(3)
    )
    h, w = np.mgrid[0:40, 0:40] / 39
    maps["lamp"] = (
        col("ff8b28") + (np.sin(h * np.pi) * np.sin(w * np.pi))[:, :, None] * [0.41, 0.49, 0.35]
    ) * wash(40, l=0.058)
    # Sunbreak additions use their own stream so Afterrain's maps are unchanged.
    rng = Rng(2027)
    import repaint

    maps["frontv"] = size(repaint.front_v(co), 101) * wash(101, l=0.084)
    maps["collar"] = repaint.corduroy(co) * wash(48, 32, l=0.05)
    return maps
