"""texel_tex.py - Part 4's chunky PS2 tiling textures, written to library/tex/p4/ with a tile table (tiles.json).

The look is style-audit/marv-s2's: small textures (40-128 texels), crisp, readable, blocky. One texel density for
every surface: TEXEL metres per texel, so a texture of N texels tiles every N * TEXEL metres. Each file is stored
nearest-upscaled to about 1024 px (as the style-audit p_*.png are) so the renderer's bilinear filter cannot
smooth the blocks away.

Two kinds:
  made here     club floor, walls, ceiling, booth vinyl, table wood, metals, stage deck, bar onyx, stools, truss,
                car seat cloth, dash plastic, headliner, car paint, rear bench, radio, mop bucket, skin (hand prop)
  street        Part 2's tex/*.png (asphalt, kerb, pavement, stucco, ...) resampled to the same texel size

usage: python3 kit/texel_tex.py
"""
import json
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "library", "tex", "p4")
TEXEL = 0.025
rng = np.random.default_rng(4)
TILES = {}


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def noise(n, scale, seed):
    """Tileable value noise: a random grid, bicubic up-sampled with wrap."""
    r = np.random.default_rng(seed).random((scale, scale))
    big = np.tile(r, (3, 3))
    im = Image.fromarray((big * 255).astype(np.uint8)).resize((n * 3, n * 3), Image.BICUBIC)
    return np.asarray(im, float)[n:2 * n, n:2 * n] / 255


def grain(n, k=0.12):
    return (1 - k / 2 + k * rng.random((n, n)))[..., None]


def save(name, a, card=False):
    n = a.shape[1]
    up = max(1, 1024 // max(a.shape[:2]))
    mode = "RGBA" if a.shape[2] == 4 else "RGB"
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), mode)
    im.resize((a.shape[1] * up, a.shape[0] * up), Image.NEAREST).save(os.path.join(OUT, name + ".png"))
    TILES[name] = [f"tex/p4/{name}.png", round(n * TEXEL, 4), card]


def flat(n, col, k=0.14, big=0.16, seed=1):
    a = np.tile(hexc(col), (n, n, 1))
    a *= grain(n, k)
    a *= (1 - big / 2 + big * noise(n, 6, seed))[..., None]
    return a


def club_carpet():
    n = 64
    a = flat(n, "#3a2232", 0.18, 0.2, 2)
    u, v = np.meshgrid(np.arange(n), np.arange(n))
    diamond = ((np.abs((u % 16) - 8) + np.abs((v % 16) - 8)) == 6)
    a[diamond] = a[diamond] * 0.4 + hexc("#7a4a1e") * 0.6
    dots = ((u % 16) == 8) & ((v % 16) == 8)
    a[dots] = hexc("#5a2a5a")
    save("club_carpet", a)


def club_wall():
    n = 64
    a = flat(n, "#3a2236", 0.14, 0.22, 3)
    x = np.arange(n) % 32
    a[:, x == 0] *= 0.45
    a[:, x == 1] *= 0.75
    a[:, x == 31] *= 1.15
    save("club_wall", a)


def club_ceiling():
    n = 64
    a = flat(n, "#2a2226", 0.2, 0.2, 4)
    g = (np.arange(n) % 24 == 0)
    a[g] *= 0.5
    a[:, g] *= 0.5
    save("club_ceiling", a)


def booth_vinyl():
    """Tufted red vinyl: diamond quilting with a button at each crossing, 20 cm tufts."""
    n = 64
    u, v = np.meshgrid(np.arange(n), np.arange(n))
    a = np.tile(hexc("#b02436"), (n, n, 1))
    du = np.abs(((u + v) % 16) - 8) / 8
    dv = np.abs(((u - v) % 16) - 8) / 8
    pillow = np.minimum(du, dv)
    a *= (0.62 + 0.55 * pillow)[..., None]
    seam = (du < 0.13) | (dv < 0.13)
    a[seam] *= 0.6
    btn = (((u + v) % 16) == 0) & (((u - v) % 16) == 0)
    a[btn] = hexc("#3a0a12")
    a *= grain(n, 0.08)
    save("booth_vinyl", a)


def wood_dark():
    n = 64
    a = np.tile(hexc("#6a4228"), (n, n, 1))
    y = np.arange(n)
    plank = (y % 16 == 0)
    rings = np.sin(np.arange(n)[None, :] * 0.35 + noise(n, 4, 6) * 9)
    a *= (0.82 + 0.16 * rings)[..., None]
    a[plank] *= 0.5
    a *= grain(n, 0.1)
    save("wood_dark", a)


def metal_dark():
    n = 40
    a = np.tile(hexc("#8a8a94"), (n, n, 1))
    a *= (0.85 + 0.25 * np.tile(rng.random((1, n)), (n, 1)))[..., None]
    a *= grain(n, 0.1)
    save("metal_dark", a)


def chrome():
    n = 40
    a = np.tile(hexc("#d8d8e0"), (n, n, 1))
    a *= (0.75 + 0.35 * noise(n, 3, 7))[..., None]
    a *= grain(n, 0.06)
    save("chrome", a)


def stage_deck():
    n = 64
    a = flat(n, "#2c2a30", 0.16, 0.2, 8)
    a[np.arange(n) % 8 == 0] *= 0.45
    for r in range(0, n, 8):
        cut = rng.integers(0, n)
        a[r:r + 8, cut] *= 0.5
    save("stage_deck", a)


def onyx():
    n = 64
    a = np.tile(hexc("#e2b878"), (n, n, 1))
    veins = np.abs(np.sin(noise(n, 5, 9) * 14 + noise(n, 3, 10) * 6))
    a *= (0.55 + 0.55 * veins)[..., None]
    a *= grain(n, 0.1)
    save("onyx", a)


def bar_front():
    n = 64
    a = np.tile(hexc("#4a2a2e"), (n, n, 1))
    x = np.arange(n) % 8
    a[:, x == 0] *= 0.55
    a[:, x == 4] *= 1.12
    a *= grain(n, 0.12)
    save("bar_front", a)


def stool_vinyl():
    n = 40
    a = flat(n, "#a02232", 0.12, 0.25, 11)
    a[np.arange(n) % 10 == 0] *= 0.7
    save("stool_vinyl", a)


def neutral():
    """Grain only, mid-light: multiplies a piece's own colour, for anything left tinted by its colour."""
    n = 64
    a = np.tile(hexc("#d0d0d0"), (n, n, 1))
    a *= grain(n, 0.22)
    a *= (0.85 + 0.3 * noise(n, 6, 12))[..., None]
    save("neutral", a)


def mop_plastic():
    n = 40
    a = flat(n, "#d8b21a", 0.14, 0.2, 13)
    a[np.arange(n) % 10 == 0] *= 0.75
    save("mop_plastic", a)


def mop_head():
    n = 40
    a = np.tile(hexc("#cfc6b0"), (n, n, 1))
    a *= (0.6 + 0.5 * np.tile(rng.random((1, n)), (n, 1)))[..., None]
    a *= grain(n, 0.15)
    save("mop_head", a)


def water():
    n = 40
    a = flat(n, "#6a6a52", 0.2, 0.4, 14)
    save("water", a)


def seat_cloth():
    n = 64
    u, v = np.meshgrid(np.arange(n), np.arange(n))
    a = np.tile(hexc("#3a3a40"), (n, n, 1))
    a *= np.where(((u // 2 + v // 2) % 2) == 0, 1.08, 0.88)[..., None]
    pleat = (v % 12 == 0)
    a[pleat] *= 0.55
    a *= grain(n, 0.12)
    save("seat_cloth", a)


def dash_plastic():
    n = 40
    a = flat(n, "#2a2a2e", 0.24, 0.18, 15)
    save("dash_plastic", a)


def headliner():
    n = 64
    a = flat(n, "#8a8780", 0.16, 0.16, 16)
    a[np.arange(n) % 32 == 0] *= 0.75
    save("headliner", a)


def car_paint():
    n = 64
    a = flat(n, "#c8c8c8", 0.1, 0.14, 17)
    save("car_paint_n", a)


def frame_metal():
    n = 40
    a = flat(n, "#9a9ea4", 0.14, 0.2, 18)
    save("frame_metal", a)


def skin():
    n = 40
    a = flat(n, "#c48a66", 0.08, 0.14, 19)
    save("skin", a)


def radio_face():
    n = 40
    a = flat(n, "#1a1a1c", 0.2, 0.15, 20)
    a[np.arange(n) % 4 == 0] *= 1.4
    save("radio_face", a)


STREET = {
    "asphalt": 3.0, "pavement": 1.5, "kerb": 1.0, "roadline": 2.6, "dirt": 2.0, "stucco_lit": 2.4,
    "stucco_warm": 2.4, "stucco_pink": 2.4, "stucco_green": 2.4, "brick": 1.2, "clapboard": 1.5,
    "corrugated": 1.2, "awning": 1.6, "metal": 1.0, "bark": 1.2, "car_paint": 1.6, "window_upper": 1.5,
    "window_shop": 2.6, "door": 2.2, "signband": 2.0,
}
CARDS = {"palm_frond": 3.2, "shrub": 1.4, "grass": 1.2}


def street():
    for name, m in {**STREET, **CARDS}.items():
        src = Image.open(os.path.join(ROOT, "library", "tex", name + ".png"))
        card = name in CARDS
        src = src.convert("RGBA" if card else "RGB")
        w, h = src.size
        nw = max(8, round(m / TEXEL))
        nh = max(8, round(nw * h / w))
        small = src.resize((nw, nh), Image.BOX)
        a = np.asarray(small, float)
        if card:
            a[..., 3] = np.where(a[..., 3] > 127, 255, 0)
        TILE_W = nw
        up = max(1, 1024 // max(nw, nh))
        Image.fromarray(a.astype(np.uint8), "RGBA" if card else "RGB").resize((nw * up, nh * up), Image.NEAREST) \
            .save(os.path.join(OUT, "st_" + name + ".png"))
        TILES["st_" + name] = [f"tex/p4/st_{name}.png", round(TILE_W * TEXEL, 4), card]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (club_carpet, club_wall, club_ceiling, booth_vinyl, wood_dark, metal_dark, chrome, stage_deck, onyx,
              bar_front, stool_vinyl, neutral, mop_plastic, mop_head, water, seat_cloth, dash_plastic, headliner,
              car_paint, frame_metal, skin, radio_face, street):
        f()
    json.dump({"texel_m": TEXEL, "tiles": TILES}, open(os.path.join(OUT, "tiles.json"), "w"), indent=1)
    print(len(TILES), "textures, texel", TEXEL, "m:", " ".join(f"{k}={v[1]}" for k, v in TILES.items()))
