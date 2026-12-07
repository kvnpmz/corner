"""textures.py - every surface in the film, painted in code, tileable, with the light already
in them.

Why code and not photos: the era painted its surfaces and baked the shading in.  A photo tile
carries modern lens character and, worse, cannot be generated deterministically from a seed.
Every generator here is seeded, so the same command produces the same PNG (NFR-1).

Two rules the whole file obeys:

1. **Periodic by construction.**  Noise is built in the frequency domain (FFT) so it wraps
   exactly at the tile edge; brick courses, boards, ribs and tiles are snapped to the tile grid;
   anything stochastic is passed through `wrap_smooth`.  `wrap_error()` measures the seam of
   every result and the manifest records it, so a surface that would show a seam fails its own
   test instead of failing on screen.
2. **Light is painted, not lit.**  Each map carries its own value ramp (`bake`), because 2004
   baked the sun into the texture.  The engine's job is then one sun and a weak fill.

Every tiled entry in MANIFEST declares `metres` - the real-world size of one tile - so tiling in
the scene is arithmetic (`uv = world / metres`, see kit/uvbake.py + src/textures.tsx).

usage:
    python3 kit/textures.py                # writes tex/*.png + tex/manifest.json
    python3 kit/textures.py --sheet        # ... and tex/_sheet.png, a contact sheet to look at
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tex")
S = 256


# ---------------------------------------------------------------- periodic noise
def noise(shape=(S, S), freq=4, octaves=4, seed=1, gain=0.55):
    """1/f noise that wraps exactly.  `freq` is the number of features across the tile."""
    rng = np.random.default_rng(seed)
    h, w = shape
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    f = np.sqrt(fx ** 2 + fy ** 2)
    f[0, 0] = 1e-9
    out = np.zeros((h, w))
    amp = 1.0
    for o in range(octaves):
        band = np.exp(-((f * (max(w, h) / freq) - 2 ** o) ** 2) / 0.55)
        ph = rng.normal(0, 1, (h, w)) + 1j * rng.normal(0, 1, (h, w))
        field = np.real(np.fft.ifft2(ph * band))
        field /= field.std() + 1e-9
        out += amp * field
        amp *= gain
    out -= out.min()
    out /= out.max() + 1e-9
    return out


def wrapdist(a, period):
    """Distance to the nearest multiple of `period`, measured the way a tiling sees it: both
    ends of the tile are the same distance from the joint, so the tile joins mid-pattern."""
    a = np.asarray(a, np.float64)
    return np.abs(((a + period / 2.0) % period) - period / 2.0)


def wrap_smooth(a, n=8):
    """Force exact periodicity on a noise-like tile: blend the image with itself rolled by n px,
    ramping in over the outer n px on each axis.  Only for stochastic surfaces - on a pattern
    with courses or ribs it would smear them, and those are built periodic instead."""
    out = a.copy()
    for axis in (0, 1):
        roll = np.roll(a, n, axis=axis)
        ramp = np.clip(np.arange(n) / n, 0, 1)
        t = np.ones(a.shape[:2], np.float32)
        lo = [slice(None)] * 2
        hi = [slice(None)] * 2
        lo[axis] = slice(0, n)
        hi[axis] = slice(a.shape[axis] - n, a.shape[axis])
        # the ramp runs along the axis being smoothed, so it broadcasts across the other one
        shape = [1, 1]
        shape[axis] = n
        t[tuple(lo)] = ramp.reshape(shape)
        t[tuple(hi)] = ramp[::-1].reshape(shape)
        t = t[..., None] if a.ndim == 3 else t
        out = out * (1 - 0.5 * t) + roll * (0.5 * t)
    return out


def col(hexs):
    h = hexs.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


# The rendered colour autumn foliage must land on, before the film's grade: the reference's
# canopy median #344730 taken back through the 12 % warm soft light.  Foliage is drawn UNLIT
# (src/textures.tsx Card), so this IS the final rendered value and not an albedo.
TARGET_FROND = col("#26332B")


def mix(a, b, t):
    """Two colours mixed by a field t (h, w): returns an image."""
    t = np.clip(t, 0, 1)
    return a[None, None, :] * (1 - t[..., None]) + b[None, None, :] * t[..., None]


def blend(img, colour, t):
    """An image blended toward one colour by a field t (0 = the image, 1 = the colour)."""
    t = np.clip(t, 0, 1)
    if t.ndim == 2:
        t = t[..., None]
    return img * (1 - t) + colour[None, None, :] * t


def grain(rgb, amount=0.06, seed=3):
    """Fine tooth, so an 8x8 block of the render never has a standard deviation of 0."""
    h, w = rgb.shape[:2]
    n = 0.6 * noise((h, w), 128, 3, seed) + 0.4 * noise((h, w), 32, 2, seed + 7)
    n = (n - 0.5) * 2
    out = rgb * (1 + amount * n[..., None])
    return wrap_smooth(np.clip(out, 0, 1), max(4, min(h, w) // 16))


def dither_quantise(rgb, bits=5, seed=5):
    """The console's finish: 5 bits a channel with an ordered dither, so a wall has a visible
    pattern instead of a smooth gradient.  Applied after the light is baked."""
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]],
                     np.float32) / 16.0 - 0.5
    h, w = rgb.shape[:2]
    d = np.tile(bayer, (h // 4 + 1, w // 4 + 1))[:h, :w]
    step = 1.0 / (2 ** bits - 1)
    v = rgb + (d * step * 0.9)[..., None]
    return np.clip(np.round(v / step) * step, 0, 1)


def bake(base, ramp=(0.80, 1.06), light=None, quant=True, bits=5):
    """Bake a value ramp and the era's finish into an albedo map.  Nothing here may depend on
    the tile's own row or column index: any such term is a seam repeated every few metres."""
    rgb = base if light is None else base * (ramp[0] + (ramp[1] - ramp[0]) * light)[..., None]
    rgb = np.clip(rgb, 0, 1)
    if quant:
        rgb = dither_quantise(rgb, bits)
    return rgb


# ---------------------------------------------------------------- the surfaces
def stucco(hex_lit="#A6BACD", hex_shadow="#61778C", seed=11):
    """Trowelled render: mottle, trowel arcs, weather stains.  The reference's stucco is a warm
    pale with the hue shifting in shadow, not just the value."""
    n1 = noise(freq=5, octaves=5, seed=seed)
    n2 = noise(freq=13, octaves=4, seed=seed + 1)
    yy, xx = np.mgrid[0:S, 0:S] / S
    arcs = 0.5 + 0.5 * np.sin(2 * np.pi * (yy * 4.0 + 0.22 * np.sin(2 * np.pi * xx + 1.3)))
    t = 0.12 + 0.52 * n1 + 0.26 * (n2 - 0.5) + 0.12 * (arcs - 0.5)
    base = mix(col(hex_shadow), col(hex_lit), t)
    stain = noise(freq=3, octaves=3, seed=seed + 5)
    base = base * (1 - 0.10 * np.clip((stain - 0.72) * 3.5, 0, 1)[..., None])
    base = grain(base, 0.05, seed + 2)
    return bake(base, (0.88, 1.03), 0.35 + 0.65 * n1)


def brick(seed=21, lit="#5C738A", dark="#3B4E62", mortar="#93A2AE"):
    """8 courses x 4 bricks a tile: at 1.2 m that is 15 cm courses and 30 cm bricks, and both
    periods divide the tile exactly, so the courses join at the seam."""
    yy, xx = np.mgrid[0:S, 0:S]
    bh, bw = S / 8.0, S / 4.0
    row = (yy // bh).astype(int)
    xo = (xx + (row % 2) * bw * 0.5) % S
    bx = (xo // bw).astype(int)
    rng = np.random.default_rng(seed)
    tint = rng.uniform(0.74, 1.12, (8, 8))[row, bx]
    jx = wrapdist(xo, bw)
    jy = wrapdist(yy, bh)
    joint = np.clip((np.minimum(jx, jy) - 1.0) / 1.6, 0, 1)
    n = noise(freq=9, octaves=4, seed=seed + 1)
    body = mix(col(dark), col(lit), 0.30 + 0.55 * n) * tint[..., None]
    out = body * joint[..., None] + col(mortar) * (1 - joint[..., None])
    out *= (1 - 0.16 * (1 - np.clip(np.minimum(jy, bh - jy) / 3.0, 0, 1)))[..., None]
    out = grain(out, 0.07, seed + 2)
    return bake(out, (0.92, 1.02), 0.4 + 0.6 * n)


def asphalt(seed=31, lit="#55636F", dark="#343E4A"):
    """Aggregate: dark stone chips in warm bitumen.

    Measured against the reference: a daylight road is (70, 66, 60), one in shade (33, 27, 24).
    The first pass used lit #5E5A53 / dark #38352F, which rendered to a graded (99, 85, 68) -
    ΔE 12.1 from the reference, and 12.1 is out of tolerance.  The fault was albedo, not light:
    a neutral-ish aggregate at 0.26-0.34 value times the key lands at the reference's 0.27.
    Warmth on the road has to come from the grade, once, or every surface goes orange at once."""
    n = noise(freq=6, octaves=4, seed=seed)
    chips = noise(freq=64, octaves=3, seed=seed + 1)
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:S, 0:S]
    base = mix(col(dark), col(lit), 0.25 + 0.45 * n)
    for _ in range(2200):
        x, y = rng.integers(0, S, 2)
        v = rng.uniform(-0.07, 0.11)
        base[y % S, x % S] = np.clip(base[y % S, x % S] + v, 0, 1)
    base = base * (0.9 + 0.2 * chips)[..., None]
    base = grain(base, 0.09, seed + 4)
    return bake(base, (0.9, 1.05), 0.3 + 0.7 * n)


def concrete_pave(seed=41, lit="#8493A1", dark="#5C6C7A", jointhex="#42505C"):
    """Pavement slabs: 2 x 2 a tile (0.75 m each), joints, cracks."""
    yy, xx = np.mgrid[0:S, 0:S]
    bw = S / 2.0
    jx = wrapdist(xx, bw)
    jy = wrapdist(yy, bw)
    joint = np.clip((np.minimum(jx, jy) - 1.0) / 2.0, 0, 1)
    n = noise(freq=8, octaves=4, seed=seed)
    slab = (xx // bw + (yy // bw) * 2).astype(int)
    rng = np.random.default_rng(seed)
    tint = rng.uniform(0.9, 1.08, 4)[slab]
    body = mix(col(dark), col(lit), 0.35 + 0.5 * n) * tint[..., None]
    out = body * joint[..., None] + col(jointhex) * (1 - joint[..., None])
    cr = noise(freq=3, octaves=3, seed=seed + 9)
    out *= (1 - 0.18 * ((cr > 0.80) & (cr < 0.815))[..., None])
    # damp: broad patches of standing wetness that darken and cool the slab; the joints and
    # the slab edges stay darker than the field, which is what a damp pavement reads as
    damp = noise(freq=2, octaves=4, seed=seed + 13)
    out *= (1 - 0.26 * np.clip((damp - 0.42) * 2.0, 0, 1))[..., None]
    out *= (1 - 0.14 * (1 - joint)[..., None])
    out = grain(out, 0.06, seed + 2)
    return bake(out, (0.90, 1.03), 0.4 + 0.6 * n)


def kerb(seed=51):
    """Concrete kerbstone with a worn painted stripe."""
    yy, xx = np.mgrid[0:S, 0:S] / S
    n = noise(freq=10, octaves=4, seed=seed)
    body = mix(col("#66798A"), col("#9AABBA"), 0.3 + 0.55 * n)
    stripe = np.exp(-((yy - 0.5) ** 2) / 0.012)
    chip = noise(freq=16, octaves=3, seed=seed + 3)
    body = blend(body, col("#BCC8D0"), stripe * np.clip((chip - 0.30) / 0.25, 0, 1) * 0.85)
    body = blend(body, col("#4C5C6A"), np.clip((np.abs(yy - 0.5) - 0.30) / 0.2, 0, 1) * 0.35)
    body = grain(body, 0.07, seed + 1)
    return bake(body, (0.9, 1.04), 0.4 + 0.6 * n)


def clapboard(seed=61, lit="#7A8FA2", dark="#4E6274"):
    """Weatherboard: 8 boards a tile (0.19 m each), each a shade, shadow under its lip."""
    yy, xx = np.mgrid[0:S, 0:S]
    bh = S / 8.0
    row = (yy // bh).astype(int)
    f = (yy % bh) / bh
    rng = np.random.default_rng(seed)
    tint = rng.uniform(0.86, 1.10, 16)[row % 16]
    gn = noise(freq=3, octaves=3, seed=seed + 1, shape=(S, S // 8))
    gn = np.repeat(gn, 8, axis=1)
    body = mix(col(dark), col(lit), 0.3 + 0.5 * gn) * tint[..., None]
    body *= (1 - 0.22 * np.clip((f - 0.55) / 0.45, 0, 1))[..., None]
    body *= (0.94 + 0.06 * np.clip(f / 0.2, 0, 1))[..., None]
    body = grain(body, 0.05, seed + 2)
    return bake(body, (0.9, 1.03), 0.4 + 0.6 * gn)


def corrugated(seed=71, lit="#7F93A4", dark="#465A6C"):
    """Ribbed sheet metal: 8 ribs a tile, rust creeping through the paint."""
    yy, xx = np.mgrid[0:S, 0:S] / S
    rib = (np.sin(xx * 2 * np.pi * 8) * 0.5 + 0.5) ** 1.4
    n = noise(freq=6, octaves=4, seed=seed)
    body = mix(col(dark), col(lit), 0.25 + 0.5 * n)
    body *= (0.62 + 0.48 * rib)[..., None]
    rust = np.clip((noise(freq=7, octaves=4, seed=seed + 4) - 0.52) * 2.6, 0, 1) * 0.85
    body = blend(body, col("#4E5A62"), rust * 0.75)
    body = grain(body, 0.06, seed + 3)
    return bake(body, (0.92, 1.04), 0.4 + 0.6 * n)


def tile_floor(seed=81, lit="#C6BCA6", dark="#8F8674", grout="#6B6355"):
    yy, xx = np.mgrid[0:S, 0:S]
    t = S / 4.0
    jx = wrapdist(xx, t)
    jy = wrapdist(yy, t)
    joint = np.clip((np.minimum(jx, jy) - 1.0) / 2.0, 0, 1)
    n = noise(freq=8, octaves=4, seed=seed)
    rng = np.random.default_rng(seed)
    slab = (xx // t + (yy // t) * 4).astype(int)
    body = mix(col(dark), col(lit), 0.35 + 0.5 * n) * rng.uniform(0.92, 1.06, 16)[slab][..., None]
    out = body * joint[..., None] + col(grout) * (1 - joint[..., None])
    return bake(grain(out, 0.05, seed + 1), (0.92, 1.03), 0.4 + 0.6 * n)


def wallpaper(seed=91):
    """A 1970s interior: vertical stripe, a small motif, damp in a band."""
    yy, xx = np.mgrid[0:S, 0:S] / S
    n = noise(freq=6, octaves=4, seed=seed)
    # a cosine, not a sine: with a sine the tile's own edge falls exactly on a stripe boundary
    # and the first and last columns land half a stripe apart, which the seam test catches
    s6 = np.cos(xx * 2 * np.pi * 6)
    stripe = 0.5 + 0.5 * np.sign(s6)
    stripe = np.where(np.abs(s6) < 0.06, 0.5, stripe)          # soft edge, still periodic
    dot = (np.abs(np.sin(yy * 2 * np.pi * 12)) * np.abs(np.sin(xx * 2 * np.pi * 12)))
    base = mix(col("#8E8567"), col("#B9AE8B"), stripe * 0.55 + 0.25 * n)
    base = base * (1 - 0.10 * (dot > 0.72)[..., None])
    base *= (1 - 0.16 * np.exp(-((yy - 0.5) ** 2) / 0.02))[..., None]
    return bake(grain(base, 0.04, seed + 2), (0.92, 1.03), 0.4 + 0.6 * n)


def dirt_verge(seed=101):
    yy, xx = np.mgrid[0:S, 0:S] / S
    n = noise(freq=5, octaves=5, seed=seed)
    base = mix(col("#7A5F3E"), col("#A98A5F"), 0.25 + 0.6 * n)
    pebble = noise(freq=26, octaves=2, seed=seed + 3)
    base = base * (0.9 + 0.2 * (pebble > 0.6))[..., None]
    return bake(grain(base, 0.1, seed + 1), (0.9, 1.04), 0.3 + 0.7 * n)


def signband(seed=111, field="#22343E", trim="#B7C2C8"):
    """A blank sign band: a painted panel with a raised border.  No words (G-PURE): a shopfront
    is read by the shape of its sign, never by its lettering."""
    yy, xx = np.mgrid[0:S, 0:S]
    n = noise(freq=7, octaves=3, seed=seed)
    body = mix(col(field), col("#3E5664"), 0.35 + 0.5 * n)
    border = ((xx < 12) | (xx > S - 13) | (yy < 10) | (yy > S - 11))
    body = np.where(border[..., None], col(trim), body).astype(np.float32)
    body *= (1 - 0.22 * np.exp(-((yy - S / 2.0) ** 2) / (0.10 * S) ** 2))[..., None]
    return bake(grain(body, 0.05, seed + 1), (0.92, 1.04), 0.45 + 0.55 * n)


def car_paint(seed=121, hexc="#4C667C"):
    """Baked panel shading: bright along the shoulder, dirty along the sill.  No clearcoat."""
    yy, xx = np.mgrid[0:S, 0:S] / S
    n = noise(freq=5, octaves=4, seed=seed)
    body = col(hexc) * (0.86 + 0.28 * n)[..., None]
    body *= (0.90 + 0.16 * np.cos(2 * np.pi * (yy - 0.25)))[..., None]
    return bake(grain(body, 0.04, seed + 1), (0.95, 1.03), None)


def metal_paint(seed=131, hexc="#3E4A54"):
    yy, xx = np.mgrid[0:S, 0:S] / S
    n = noise(freq=9, octaves=4, seed=seed)
    body = col(hexc) * (0.80 + 0.4 * n)[..., None]
    rust = np.clip((noise(freq=12, octaves=3, seed=seed + 2) - 0.6) * 3, 0, 1)
    body = blend(body, col("#6E4B33"), rust * 0.6)
    return bake(grain(body, 0.06, seed + 3), (0.9, 1.06), 0.4 + 0.6 * n)


def bark(seed=141):
    """Palm trunk: horizontal leaf-scar rings and vertical fibre."""
    yy, xx = np.mgrid[0:S, 0:S] / S
    rings = (np.sin(yy * 2 * np.pi * 9 + 1.2 * np.sin(xx * 2 * np.pi)) * 0.5 + 0.5) ** 2
    fib = noise(freq=24, octaves=3, seed=seed + 1, shape=(S, S))
    base = mix(col("#3F382F"), col("#78705F"), 0.22 + 0.40 * fib + 0.34 * rings)
    return bake(grain(base, 0.07, seed + 2), (0.86, 1.06), 0.3 + 0.7 * fib)


def window_upper(seed=201, frame="#B9C6D0", wall="#8FA0AE"):
    """A domestic window, painted flat: frame, two sashes, dark glass with a warm lit edge and a
    curtain.  2004 did not model glazing - it painted it, and at 9:16 the read is the frame's
    value against the wall, not the glass."""
    yy, xx = np.mgrid[0:S, 0:S]
    n = noise(freq=9, octaves=4, seed=seed)
    body = mix(col(wall), col("#A9B8C4"), 0.3 + 0.5 * n)
    fx0, fx1 = 10, S - 11
    fy0, fy1 = 8, S - 9
    inner = (xx > fx0) & (xx < fx1) & (yy > fy0) & (yy < fy1)
    glass = mix(col("#232830"), col("#63737C"), 0.15 + 0.45 * noise(freq=4, octaves=3, seed=seed + 2))
    glass = blend(glass, col("#55606A"), np.clip((yy - S * 0.62) / (S * 0.3), 0, 1) * 0.55)
    glass = blend(glass, col("#AEBCC2"), np.clip((xx - S * 0.66) / (S * 0.2), 0, 1) * 0.35)
    body = np.where(inner[..., None], glass, body).astype(np.float32)
    lx0 = np.clip((3.4 - np.abs(xx - fx0)) / 2.2, 0, 1)
    lx1 = np.clip((3.4 - np.abs(xx - fx1)) / 2.2, 0, 1)
    ly0 = np.clip((3.4 - np.abs(yy - fy0)) / 2.2, 0, 1)
    ly1 = np.clip((3.4 - np.abs(yy - fy1)) / 2.2, 0, 1)
    m1 = np.clip((2.4 - np.abs(xx - S / 2)) / 1.6, 0, 1)
    m2 = np.clip((2.8 - np.abs(yy - S * 0.52)) / 1.8, 0, 1)
    frame_mask = np.maximum(np.maximum(np.maximum(lx0, lx1), np.maximum(ly0, ly1)),
                            np.maximum(m1, m2))
    body = blend(body, col(frame), frame_mask)
    body = body * (1 + 0.20 * (n - 0.5) * frame_mask)[..., None]
    body *= (1 - 0.30 * np.exp(-((yy - (fy1 + 5)) ** 2) / 22.0))[..., None]
    return bake(grain(body, 0.05, seed + 3), (0.94, 1.03), None)


def window_shop(seed=211, frame="#2C3236"):
    """A shop window: a big dark pane, a painted interior glow, a shelving hint, a frame."""
    yy, xx = np.mgrid[0:S, 0:S]
    n = noise(freq=7, octaves=4, seed=seed)
    inner = mix(col("#1E2426"), col("#3F4B50"), 0.2 + 0.4 * noise(freq=3, octaves=3, seed=seed + 1))
    inner = blend(inner, col("#7E8E92"), np.clip((S * 0.72 - yy) / (S * 0.25), 0, 1) * 0.45)
    inner = blend(inner, col("#8FA3A2"), np.clip((xx - S * 0.62) / (S * 0.25), 0, 1) * 0.28)
    for k in range(3):
        y0 = int(S * (0.30 + 0.20 * k))
        inner[y0:y0 + 3] = inner[y0:y0 + 3] * 0.82
    body = inner
    fr = 14
    m = np.zeros((S, S))
    m[:fr] = 1
    m[-fr:] = 1
    m[:, :fr] = 1
    m[:, -fr:] = 1
    m[S // 2 - 4:S // 2 + 4] = 1
    body = blend(body, col(frame), m)
    body = body * (1 + 0.16 * (n - 0.5) * m)[..., None]
    return bake(grain(body, 0.05, seed + 2), (0.94, 1.04), None)


def door_shop(seed=221, paint="#2E4552", wall="#8FA0AE"):
    """A panel door with a kick plate and a dusty threshold."""
    yy, xx = np.mgrid[0:S, 0:S]
    n = noise(freq=8, octaves=4, seed=seed)
    body = mix(col(wall), col("#A9B8C4"), 0.3 + 0.5 * n)
    dx0, dx1 = int(S * 0.22), int(S * 0.78)
    dy0, dy1 = int(S * 0.06), int(S * 0.97)
    leaf = np.zeros((S, S), bool)
    leaf[dy0:dy1, dx0:dx1] = True
    pn = noise(freq=6, octaves=4, seed=seed + 1)
    pcol = col(paint) * (0.86 + 0.30 * pn)[..., None]
    body = np.where(leaf[..., None], pcol, body).astype(np.float32)
    for (a0, a1) in ((0.12, 0.42), (0.48, 0.66), (0.72, 0.92)):
        a = int(S * (dy0 / S + (dy1 - dy0) / S * a0))
        b = int(S * (dy0 / S + (dy1 - dy0) / S * a1))
        body[a:b, dx0 + 14:dx1 - 14] *= 0.80
        body[a:a + 2, dx0 + 14:dx1 - 14] *= 1.14
    body[int(S * 0.90):int(S * 0.95), dx0 + 10:dx1 - 10] = col("#8C8A80")
    body[int(S * 0.52):int(S * 0.54), dx1 - 26:dx1 - 14] = col("#C8B26A")
    body *= (1 - 0.35 * np.clip((yy - S * 0.96) / (S * 0.04), 0, 1))[..., None]
    return bake(grain(body, 0.05, seed + 3), (0.94, 1.03), None)


def roadline(seed=231):
    """Worn white paint on asphalt, one dash a tile, chipped so a run of dashes reads as paint."""
    yy, xx = np.mgrid[0:S, 0:S] / S
    n = noise(freq=7, octaves=4, seed=seed)
    body = mix(col("#3A3E42"), col("#5A5F63"), 0.25 + 0.45 * n)
    wear = noise(freq=14, octaves=3, seed=seed + 1)
    band = np.clip((0.42 - np.abs(xx - 0.5)) / 0.06, 0, 1)
    paint = band * np.clip((wear - 0.30) / 0.25, 0, 1)
    body = blend(body, col("#C2C7C4"), paint)
    return bake(grain(body, 0.09, seed + 2), (0.92, 1.04), None)


def awning(seed=241, a="#2E4352", b="#A9B7C0"):
    """Striped canvas, sun-bleached: a 1970s shop awning."""
    yy, xx = np.mgrid[0:S, 0:S] / S
    n = noise(freq=10, octaves=3, seed=seed)
    stripe = (np.sin(xx * 2 * np.pi * 6) > 0).astype(np.float32)
    body = mix(col(a), col(b), stripe)
    body *= (0.84 + 0.30 * n)[..., None]
    body *= (0.92 + 0.10 * np.cos(2 * np.pi * yy))[..., None]
    return bake(grain(body, 0.06, seed + 1), (0.9, 1.04), None)


# ---------------------------------------------------------------- alpha cards
def palm_frond(seed=151):
    """One frond, RGBA, 512x256: a drooping rachis with leaflets massed into a solid blade,
    cut away only at the tips so the silhouette is a fringe and not a wire frame.

    The first pass drew 74 leaflets 2-4 px wide.  That is 1-2 cm on a 2.6 m card, which at
    20 m through a 24 mm lens is **sub-pixel**, so the alpha mask sampled them as a dotted
    grid - the palm read as a whisker and, worse, as a moire screen over the wall behind it.
    The reference palm (frame 03, right edge) is the opposite: a dense soft mass whose edge is
    serrated, because its leaflets overlap and it is the *tips* that separate.

    So the leaflets here are wide (10-20 px), long, and overlap about 45 % at the base, with
    the gaps opening up toward the tip.  The alpha is not thresholded to 0/1 in the image: it
    keeps the drawn edge, and the material's Mask 0.5 does the cutting at render size."""
    W, H = 512, 256
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)

    def spine(t):
        return 8 + (W - 20) * t, H * 0.40 + H * 0.36 * (t ** 2.0)

    # FOLIAGE IS DRAWN UNLIT (see Card() in src/textures.tsx), so these values ARE the rendered
    # colour - nothing multiplies them by a key light afterwards.  That is the whole point:
    # lit dynamically, this same material measured luminance 70 on the sunlit shot and 16 on the
    # departure shot, a 4.4x swing across one film, because the crowns are double-sided cards
    # whose normals face every direction.  The reference's canopy measures within a few points
    # of one value across all twelve frames - 2004 foliage was painted, not lit.
    #
    # Target: the reference's canopy median #344730, which is a *partly lit* canopy.  The grade
    # is a 12 % warm soft light, so the pre-grade value is #2D4430.  Note how much BLUE it
    # carries relative to a photographed leaf: the reference's foliage is a desaturated olive
    # (saturation 0.32), not the yellow-green (0.54) a naive leaf ramp produces.  The first pass
    # at #444E24 was too yellow, too saturated, and 26/255 short in blue.
    green_d = (0x19, 0x26, 0x1C, 255)     # deep shade inside the crown
    green_m = (0x24, 0x34, 0x28, 255)     # the mass
    green_l = (0x2E, 0x41, 0x31, 255)     # the canopy median, and the most common value
    green_b = (0x3D, 0x52, 0x3C, 255)     # a lit edge, still olive
    rachis = (0x40, 0x3B, 0x2C, 255)      # the stem: browner, and never brighter than a leaf

    # The blade: leaflets are wide and overlap by ~55 %, so the frond is a solid mass with a
    # serrated tip edge and a single thin dark midrib.  A sparse frond is what turned the last
    # film's palms into green ribbons with a floating brown bar where the rachis showed
    # through the gaps.
    n = 34
    for i in range(n):
        t = 0.02 + 0.96 * i / (n - 1)
        x, y = spine(t)
        prof = math.sin(math.pi * min(1.0, 0.08 + 0.92 * t)) ** 0.35
        ln = H * (0.30 + 0.55 * prof) * (0.94 + 0.10 * rng.random())
        for sgn in (-1, 1):
            ang = math.radians(58 - 24 * t) * sgn
            dx, dy = math.cos(ang) * ln * 0.86, math.sin(ang) * ln
            w = (30.0 - 14.0 * t) * (0.92 + 0.16 * rng.random())
            ex, ey = x + dx, y + dy
            norm = max(1e-6, math.hypot(dx, dy))
            px, py = -dy / norm, dx / norm
            # alternate the leaflet value in pairs so the mass carries fine tonal structure
            shade = green_l if (i + (sgn > 0)) % 3 else green_m
            d.polygon([(x + px * w * 0.62, y + py * w * 0.62),
                       (ex + px * w * 0.30, ey + py * w * 0.30),
                       (ex - px * w * 0.12, ey - py * w * 0.12),
                       (x - px * w * 0.38, y - py * w * 0.38)], fill=shade)
            # a lit edge on the outermost leaflets only, so the crown has a top light
            if i % 4 == 0:
                d.line([(x + px * w * 0.45, y + py * w * 0.45),
                        (ex + px * w * 0.18, ey + py * w * 0.18)], fill=green_b, width=2)

    # a single dark rachis over the mass - thin, so it never reads as a separate bar
    for i in range(126):
        x0, y0 = spine(i / 126.0)
        x1, y1 = spine((i + 1) / 126.0)
        d.line([(x0, y0), (x1, y1)], fill=green_d,
               width=max(2, int(4 - 2 * i / 126.0)))

    a = np.asarray(im)
    rgb = a[..., :3].astype(np.float32) / 255.0
    alpha = a[..., 3].astype(np.float32) / 255.0
    n2 = noise((H, W), 10, 3, seed + 2)
    # normalise back to the target after grain, so the card's MEDIAN lands on #2D4430 and not
    # wherever the noise happened to sit.  Unlit foliage means these values are the final
    # colour, so a 12 % luminance drift is a visible one; the grain is texture, not tone.
    rgb = grain(rgb, 0.05, seed + 3) * (0.94 + 0.12 * n2)[..., None]
    mean = rgb[alpha > 0.5].mean(0)
    rgb = np.clip(rgb * (TARGET_FROND / np.maximum(mean, 1e-6)), 0, 1)
    rgb = dither_quantise(rgb, 5)
    return np.dstack([rgb, np.clip(np.round(alpha * 4) / 4, 0, 1)])


def shrub_card(seed=161):
    """A small dusty bush as a card: clumped leaves, transparent surround."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for i in range(230):
        cx = S * (0.5 + 0.44 * (rng.random() - 0.5) * 2 * (1 - abs(rng.normal(0, 0.4))))
        cy = S * (0.62 + 0.28 * rng.normal(0, 0.55))
        r = rng.uniform(3.5, 9.0)
        # the same canopy family as palm_frond, and unlit like it: olive, not yellow-green
        shade = int(0x1E + 0x20 * rng.random())
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8],
                  fill=(shade, shade + int(0x15), shade + int(0x03), 255))
    a = np.asarray(im)
    rgb = a[..., :3].astype(np.float32) / 255.0
    alpha = a[..., 3].astype(np.float32) / 255.0
    alpha = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8))
                       .filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255.0
    rgb = grain(rgb, 0.14, seed + 1)
    return np.dstack([np.clip(dither_quantise(rgb, 5), 0, 1), np.clip(np.round(alpha * 8) / 8, 0, 1)])


def grass_card(seed=171):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for i in range(70):
        x = rng.uniform(8, S - 8)
        h = rng.uniform(60, 200)
        lean = rng.normal(0, 22)
        g = int(0x2C + 0x20 * rng.random())
        # dry grass: browner and paler than the canopy, still unlit
        d.line([(x, S - 4), (x + lean * 0.5, S - 4 - h * 0.6), (x + lean, S - 4 - h)],
               fill=(g + int(0x10), g + int(0x14), g - int(0x06), 255), width=int(rng.integers(2, 4)))
    a = np.asarray(im)
    rgb = a[..., :3].astype(np.float32) / 255.0
    alpha = a[..., 3].astype(np.float32) / 255.0
    return np.dstack([np.clip(dither_quantise(rgb, 5), 0, 1), np.clip(np.round(alpha * 8) / 8, 0, 1)])


def sky_gradient(seed=181):
    """The sky, as one vertical strip: an overcast lid, not a blue dome.

    The reference is an overcast street: the sky is a diffuse grey-white sheet with no sun
    disc and no warm band, its luminance rising slightly toward the horizon and its hue a
    cool neutral.  The old film's saturated blue was a tell of the wrong time of day; this
    strip runs #AFB7BD overhead to #D2D5D4 at the horizon, a value rise of about 30/255 over
    the top half with the hue shifting from cool blue-grey to neutral grey-white.

    The horizon sits at v = 0.455 (HZ) because the film puts this image on a card that spans
    the frame exactly: an image row IS a frame row, so the horizon lands where the
    composition wants it and no rotation is needed.  Below it is the ground haze the set
    covers anyway."""
    H, W = 512, 64
    vcol = np.linspace(0.0, 1.0, H)          # (H,) - kept 1-D so every blend stays (H, 3)
    HZ = 0.455                               # where the horizon sits in the image

    # overcast stops: a cool grey lid, brightening and desaturating toward the horizon
    top = col("#8FA6BC")
    mid = col("#AABAC8")
    haze = col("#CBD5D9")
    pale = col("#DCE0DE")

    def seg(a, b, t):
        """Blend a (H,3) or (3,) start toward a (3,) end by a (H,1) field, giving (H,3)."""
        a = np.asarray(a, np.float32)
        if a.ndim == 1:
            a = a[None, :]
        return a * (1 - t) + b[None, :] * t

    # 0 -> HZ*0.80: blue, holding value; a shallow curve so it is not a straight ramp either
    t1 = np.clip(vcol / (HZ * 0.80), 0, 1)[:, None] ** 0.70
    sky = seg(top, mid, t1)
    # HZ*0.80 -> HZ*0.97: desaturate toward the horizon's grey-blue, value barely moves
    t2 = np.clip((vcol - HZ * 0.80) / (HZ * 0.17), 0, 1)[:, None] ** 1.25
    sky = seg(sky, haze, t2)
    # the last 3 %: the reference's palest, flattest band, right on the horizon
    t3 = np.clip((vcol - HZ * 0.97) / (HZ * 0.03), 0, 1)[:, None]
    sky = seg(sky, pale, t3)

    # Below the horizon: continue from whatever the horizon ended on down to the ground haze,
    # so the two meet without a step.  The set covers this, but a step here would still show
    # through the gaps between buildings as a band across the frame.
    t4 = np.clip((vcol - HZ) / (1.0 - HZ), 0, 1)[:, None]
    below = seg(pale, np.array([0.36, 0.37, 0.38], np.float32), t4)
    # the mask must stay (H, 1) so the result is (H, 3)
    sky = np.where((vcol < HZ)[:, None], sky, below)

    out = np.repeat(sky[:, None, :], W, 1)
    # 0.6 % of grain: enough that a smooth ramp is not a dead flat field, far too little to
    # read as texture.  The era's sky was dithered, and this is the dither's carrier.
    out = np.clip(out * (1 + 0.006 * noise((H, W), 2, 3, seed)[..., None] - 0.003), 0, 1)
    return dither_quantise(out, 6, seed)


# ---------------------------------------------------------------- manifest + output
# A card is not a tile and a sky is not a tile: their edges are meant to differ.
NOT_TILED = {"palm_frond", "shrub", "grass", "sky",
             "window_upper", "window_shop", "door", "signband"}

MANIFEST = {
    # name: (function, metres one tile covers, kind)
    "stucco_lit":    (lambda: stucco("#93B0CC", "#4C6B8A", 11), 2.4, "rgb"),
    "stucco_warm":   (lambda: stucco("#7C9AB8", "#42607E", 17), 2.4, "rgb"),
    "stucco_green":  (lambda: stucco("#8AAFAE", "#4A7272", 23), 2.4, "rgb"),
    "stucco_pink":   (lambda: stucco("#A69FC2", "#5B547E", 29), 2.4, "rgb"),
    "brick":         (brick, 1.2, "rgb"),
    "asphalt":       (asphalt, 3.0, "rgb"),
    "pavement":      (concrete_pave, 1.5, "rgb"),
    "kerb":          (kerb, 1.0, "rgb"),
    "clapboard":     (clapboard, 1.5, "rgb"),
    "corrugated":    (corrugated, 1.2, "rgb"),
    "tile_floor":    (tile_floor, 1.2, "rgb"),
    "wallpaper":     (wallpaper, 1.6, "rgb"),
    "dirt":          (dirt_verge, 2.0, "rgb"),
    "signband":      (signband, 2.0, "rgb"),
    "car_paint":     (car_paint, 1.6, "rgb"),
    "metal":         (metal_paint, 1.0, "rgb"),
    "bark":          (bark, 1.2, "rgb"),
    "roadline":      (roadline, 2.6, "rgb"),
    "awning":        (awning, 1.6, "rgb"),
    "window_upper":  (window_upper, 1.5, "rgb"),
    "window_shop":   (window_shop, 2.6, "rgb"),
    "door":          (door_shop, 2.2, "rgb"),
    "palm_frond":    (palm_frond, 2.6, "rgba"),
    "shrub":         (shrub_card, 1.4, "rgba"),
    "grass":         (grass_card, 1.2, "rgba"),
    "sky":           (sky_gradient, 90.0, "rgb"),
}


def wrap_error(arr):
    """Seam test against the tile's own internal variation, not an absolute number: a tile
    whose left edge differs from its right edge by no more than its own neighbouring columns
    usually do cannot show a seam.  Returns (ratio, edge step, internal step)."""
    a = arr[..., :3] * 255.0
    ex = np.abs(a[:, 0] - a[:, -1]).mean()
    ey = np.abs(a[0, :] - a[-1, :]).mean()
    ix = np.abs(np.diff(a, axis=1)).mean()
    iy = np.abs(np.diff(a, axis=0)).mean()
    return max(ex / max(ix, 1e-6), ey / max(iy, 1e-6)), float(max(ex, ey)), float(max(ix, iy))


def saturate(rgb, k=1.13):
    """Lift chroma without moving luminance: the overcast street is cool neutral, and its
    measured mean saturation was 0.246 against the brief's 0.26 floor.  A uniform 13 % chroma
    lift keeps every hue exactly where it is and is applied to every painted surface, so no
    one material drifts out of the palette."""
    g = rgb.mean(axis=2, keepdims=True)
    return np.clip(g + (rgb - g) * k, 0, 1)


def main():
    os.makedirs(OUT, exist_ok=True)
    man, tiles = {}, []
    for name, (fn, metres, kind) in MANIFEST.items():
        arr = fn()
        if kind == "rgb":
            arr = saturate(arr, 1.05 if name == "sky" else 1.13)
        if kind == "rgba":
            Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGBA") \
                 .save(os.path.join(OUT, name + ".png"))
            err, step, inner = wrap_error(arr[..., :3] * arr[..., 3:4])
        else:
            Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGB") \
                 .save(os.path.join(OUT, name + ".png"))
            err, step, inner = wrap_error(arr)
        man[name] = {"file": "tex/%s.png" % name, "metres": metres, "kind": kind,
                     "tile": name not in NOT_TILED,
                     "wrap": round(float(err), 2), "wrap_step": round(float(step), 1),
                     "px": int(arr.shape[1])}
        tiles.append(arr)
        print("%-14s %s %4dpx  %.1f m  seam x%.2f its own variation (%.1f/255 vs %.1f)"
              % (name, kind, arr.shape[1], metres, err, step, inner))

    with open(os.path.join(OUT, "manifest.json"), "w") as f:
        json.dump(man, f, indent=1, sort_keys=True)

    worst = max(v["wrap"] for v in man.values() if v["tile"])
    print("\nwrap: worst edge/internal ratio %.2f (1.00 = the seam is no worse than the interior)"
          % worst)
    if worst > 2.2:
        print("FAIL: a tiled surface would show a seam", file=sys.stderr)
        return 1
    print("wrap: %d tiled surfaces all periodic; %d cards/sky exempt (their edges are meant to "
          "differ)" % (sum(1 for v in man.values() if v["tile"]), len(NOT_TILED)))

    if "--sheet" in sys.argv:
        cols, cell = 6, 256
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cell, rows * cell), (24, 24, 24))
        for i, t in enumerate(tiles):
            rgb = np.clip(t[..., :3], 0, 1)
            if t.shape[2] == 4:
                a = t[..., 3:4]
                rgb = rgb * a + 0.10 * (1 - a)
            im = Image.fromarray((rgb * 255).astype(np.uint8))
            sheet.paste(im.resize((cell, cell)), ((i % cols) * cell, (i // cols) * cell))
        sheet.save(os.path.join(OUT, "_sheet.png"))
        print("sheet: tex/_sheet.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
