"""Painted set pieces for the Villa Rosa loggia: facade with baked light pools, arch window,
shutters, foliage, garden wall, tabletop and small prop textures."""
import numpy as np, cv2
from PIL import Image, ImageDraw
from paintlib import *
from art_env import paint_stucco, paint_stone, paint_rooftiles, paint_tablecloth, FONT_B, FONT_I
from art_props import paint_window


def paint_facade(w=1024, h=1024, seed=101, lantern=(0.755, 0.39), window=(0.34, 0.37)):
    """Ochre stucco wall with baked gouache light pools around the lantern & window, stone wainscot,
    exposed patches, vine shadows and top spill from the string lights."""
    base = np.asarray(paint_stucco(512, 512, base=(208, 154, 98), light=(246, 210, 148), dark=(112, 72, 58),
                                   accent=(190, 122, 84), seed=seed, cracks=16, chunky=1)).astype(np.float32) / 255
    img = cv2.resize(base, (w, h), interpolation=cv2.INTER_CUBIC)
    y, x = np.mgrid[:h, :w].astype(np.float32)
    u, v = x / w, y / h
    # dusk tint: cooler violet toward bottom & top edges
    img = mix(img, img * np.array([0.60, 0.54, 0.74], np.float32), 0.30 + 0.55 * np.clip((v - 0.30) / 0.70, 0, 1))
    img = mix(img, img * np.array([0.66, 0.62, 0.84], np.float32), 0.45 * np.clip((0.18 - v) / 0.18, 0, 1))
    # stone wainscot at the bottom
    wain = smooth((v - 0.80 - 0.010 * np.sin(u * 46)) / 0.012)
    st = np.asarray(paint_stone(512, 256, base=(172, 152, 128), seed=seed + 2, block_stone=1)).astype(np.float32) / 255
    st = cv2.resize(st, (w, h))
    st = st * np.array([0.60, 0.54, 0.72], np.float32)
    img = mix(img, st, wain)
    # painted seam shadow above wainscot
    img *= (1 - 0.30 * np.exp(-((v - 0.80) / 0.008) ** 2))[..., None]

    def pool(cx, cy, rx, ry, col, amt):
        d = np.hypot((u - cx) / rx, (v - cy) / ry)
        return mix(img, col, amt * np.exp(-d * d * 1.9))

    warm = np.array([1.0, 0.76, 0.44], np.float32)
    hot = np.array([1.0, 0.92, 0.70], np.float32)
    img = pool(lantern[0], lantern[1], 0.32, 0.25, warm, 0.68)
    img = pool(lantern[0], lantern[1], 0.11, 0.09, hot, 0.55)
    img = pool(window[0], window[1], 0.36, 0.28, warm, 0.46)
    img = pool(0.15, 0.04, 0.55, 0.13, warm, 0.40)
    img = pool(0.85, 0.02, 0.25, 0.10, warm, 0.42)
    # gouache trowel dabs re-unify the light washes
    dabs(img, 190, seed + 5, [warm * 0.92, np.array([0.78, 0.58, 0.44], np.float32), np.array([0.52, 0.36, 0.44], np.float32)],
         radius=(14, 54), elong=(1.5, 3.2), alpha=(0.05, 0.16), angle=(-20, 20), soft=True)
    # vine shadows on the left edge
    r = R(seed + 7)
    for i in range(30):
        cx, cy = r.uniform(0.0, 0.24), r.uniform(0.04, 0.78)
        a = r.uniform(-1.2, 1.2)
        L = r.uniform(0.03, 0.10)
        m = np.zeros((h, w), np.float32)
        p0 = (int(cx * w), int(cy * h)); p1 = (int((cx + L * np.cos(a)) * w), int((cy + L * np.sin(a)) * h))
        cv2.line(m, p0, p1, 1.0, int(r.integers(2, 5)), cv2.LINE_AA)
        img = mix(img, np.array([0.15, 0.11, 0.17], np.float32), 0.34 * m)
    # soot streak under the lantern & a drain pipe shadow on the right
    img *= (1 - 0.18 * np.exp(-((u - lantern[0]) / 0.05) ** 2) * smooth((v - 0.42) / 0.20) * smooth((0.86 - v) / 0.1))[..., None]
    img *= (0.94 + 0.12 * fbm(h, w, 90, seed + 9, 3))[..., None]
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_window_arch(w=256, h=448, seed=32):
    """Glowing interior window with round-arched top; alpha=0 outside the arch (alpha-tested card)."""
    inner = np.asarray(paint_window(256, 384, seed)).astype(np.float32) / 255
    arch_h = h - 384
    big = np.zeros((h, w, 3), np.float32)
    big[arch_h:] = inner
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    cx, cy = (w - 1) / 2, arch_h
    r = np.hypot(xx - cx, yy - cy)
    ang = np.arctan2(yy - cy, xx - cx)
    t = np.clip((arch_h - yy) / max(1, arch_h), 0, 1)
    src_y = np.clip(arch_h + (arch_h - yy) * 0.50, 0, 383).astype(int)
    src_x = np.clip(cx + (xx - cx) * (1 - 0.22 * np.sin(t * np.pi / 2)), 0, w - 1).astype(int)
    top = inner[src_y, src_x]
    m = yy < arch_h
    big[m] = top[m]
    fan = (np.abs(np.sin((ang - np.pi / 2) * 4)) < 0.11) & m & (r < w * 0.5)
    ringf = (np.abs(r - w * 0.29) < 3.2) & m
    dark = np.array([0.30, 0.15, 0.08], np.float32)
    big = mix(big, dark, 0.85 * (fan | ringf).astype(np.float32))
    alpha = np.zeros((h, w), np.float32)
    alpha[(yy >= arch_h) | ((r <= w * 0.5) & m)] = 1.0
    edge = np.exp(-((r - w * 0.485) / 5.0) ** 2) * (m | (yy < arch_h + 6))
    big = mix(big, np.array([0.20, 0.10, 0.07], np.float32), 0.75 * edge)
    return to_img(np.dstack([np.clip(big, 0, 1), alpha]))


def paint_shutter(w=256, h=512, seed=111, base=(58, 98, 86), dark=(26, 44, 44), light=(132, 172, 140)):
    """Green louvered shutter with painted slats, frame and bevel."""
    y, x = grid(h, w)
    u, v = x / w, y / h
    img = np.ones((h, w, 3), np.float32) * (np.array(base, np.float32) / 255)
    frame = (u < 0.14) | (u > 0.86) | (v < 0.04) | (v > 0.96) | (np.abs(v - 0.35) < 0.02) | (np.abs(v - 0.69) < 0.02)
    slat = 24.0
    ph = (y % slat) / slat
    slat_shade = 0.50 + 0.62 * (ph ** 0.85)
    gap = smooth((0.12 - ph) / 0.08) + smooth((ph - 0.94) / 0.05)
    slatcol = np.array(base, np.float32) / 255 * slat_shade[..., None] * 1.35
    slatcol = mix(slatcol, np.array(dark, np.float32) / 255, 0.85 * gap)
    img = mix(img, slatcol, (~frame).astype(np.float32))
    # frame boards: bevel highlights
    bevel = 0.75 + 0.45 * np.exp(-((v - 0.35) / 0.012) ** 2) + 0.45 * np.exp(-((v - 0.69) / 0.012) ** 2)
    frcol = np.array(base, np.float32) / 255 * bevel[..., None] * 1.45
    img = mix(img, frcol, frame.astype(np.float32))
    img *= (1 - 0.45 * ((u < 0.022) | (u > 0.978) | (v < 0.012) | (v > 0.988)).astype(np.float32))[..., None]
    dabs(img, 50, seed + 1, [np.array(dark) / 255, np.array(light) / 255, np.array(base) / 255],
         radius=(4, 14), elong=(1.5, 3), alpha=(0.10, 0.25), angle=(80, 100), soft=True)
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_foliage(w=256, h=256, seed=121, base=(24, 58, 48), light=(66, 116, 76), dark=(10, 26, 32)):
    img = np.ones((h, w, 3), np.float32) * (np.array(base, np.float32) / 255)
    n1 = norm01(fbm(h, w, 26, seed, 4))
    n2 = norm01(fbm(h, w, 9, seed + 3, 3))
    img = mix(np.array(dark, np.float32) / 255, np.array(base, np.float32) / 255, np.clip(n1 * 1.3, 0, 1))
    img = mix(img, np.array(light, np.float32) / 255, 0.78 * smooth((n1 * 0.6 + n2 * 0.4 - 0.54) / 0.25))
    dabs(img, 120, seed + 5, [np.array(light) / 255, np.array(dark) / 255, np.array([40, 86, 62], np.float32) / 255],
         radius=(3, 9), elong=(1.2, 2.6), alpha=(0.25, 0.6), angle=(0, 180))
    return to_img(np.clip(chunks(img, 2), 0, 1))


def paint_gardenwall(w=512, h=256, seed=131, arch_u=0.36):
    """Distant wall with a glowing arched passage."""
    base = np.asarray(paint_stucco(512, 256, base=(150, 108, 82), light=(198, 150, 104), dark=(66, 52, 60),
                                   accent=(128, 86, 72), seed=seed, cracks=8, chunky=1)).astype(np.float32) / 255
    img = base * np.array([0.56, 0.48, 0.66], np.float32)
    y, x = grid(h, w)
    u, v = x / w, y / h
    au = (u - arch_u) / 0.15
    dy = (v - 0.42) / 0.58
    d = np.where(v < 0.42, np.hypot(au, dy), np.abs(au))
    inside = smooth((1 - d) / 0.05) * (v > 0.05)
    glow = np.exp(-(((u - (arch_u + 0.015)) / 0.09) ** 2 + ((v - 0.55) / 0.20) ** 2))
    inside_col = mix(np.array([0.52, 0.28, 0.18], np.float32), np.array([1.0, 0.78, 0.42], np.float32), glow)
    inside_col = mix(inside_col, np.array([0.20, 0.11, 0.13], np.float32), smooth((v - 0.55) / 0.45) * 0.55)
    img = mix(img, inside_col, inside)
    rim = np.exp(-((d - 1.0) / 0.06) ** 2) * (v > 0.05)
    img = mix(img, np.array([1.0, 0.72, 0.42], np.float32), 0.35 * rim)
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_tabletop(w=512, h=512, seed=9, pool=(0.57, 0.34)):
    """Tablecloth top with a baked candle-light pool."""
    img = np.asarray(paint_tablecloth(w, h, seed)).astype(np.float32) / 255
    y, x = grid(h, w)
    u, v = x / w, y / h
    d = np.hypot((u - pool[0]) / 0.30, (v - pool[1]) / 0.30)
    g = np.exp(-d * d * 1.7)
    img = mix(img, img * np.array([1.16, 0.98, 0.72], np.float32) + np.array([0.10, 0.06, 0.0], np.float32), 0.85 * g)
    # cool violet falloff at the back/left rim
    img = mix(img, img * np.array([0.72, 0.70, 0.86], np.float32), 0.6 * smooth((0.36 - v) / 0.3))
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_lantern_glass(w=64, h=128):
    """Emissive lantern glass: hot cream core fading to amber edges with mullion shading."""
    y, x = grid(h, w)
    u, v = x / w, y / h
    core = np.exp(-(((u - 0.5) / 0.34) ** 2 + ((v - 0.52) / 0.40) ** 2))
    img = mix(np.array([0.86, 0.42, 0.16], np.float32), np.array([1.0, 0.84, 0.48], np.float32), core)
    img = mix(img, np.array([1.0, 0.95, 0.74], np.float32), 0.7 * np.exp(-(((u - 0.5) / 0.18) ** 2 + ((v - 0.5) / 0.24) ** 2)))
    return to_img(np.clip(img, 0, 1))


def paint_halo(w=128):
    """Soft warm glow blob used as emissive halo card (edge fades to near-black so it reads on dark sky)."""
    y, x = grid(w, w)
    u, v = (x / w - 0.5) * 2, (y / w - 0.5) * 2
    d = np.hypot(u, v)
    g = np.clip(1 - d, 0, 1) ** 2.2
    img = np.zeros((w, w, 3), np.float32)
    img[..., 0] = 0.52 * g + 0.30 * g ** 3
    img[..., 1] = 0.34 * g + 0.36 * g ** 3
    img[..., 2] = 0.14 * g + 0.22 * g ** 3
    return to_img(np.clip(img, 0, 1))
