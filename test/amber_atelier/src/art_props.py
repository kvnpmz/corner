"""Painted fabrics, food, cards and light textures (gouache, chunky texels)."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from paintlib import *
from art_env import FONT_B, FONT_I, FONT_S


def paint_pinstripe(w=512, h=512, base=(26, 72, 88), stripe=(214, 198, 160), seed=21):
    img = np.ones((h, w, 3), np.float32) * (np.array(base, np.float32) / 255)
    y, x = grid(h, w)
    weave = 0.9 + 0.10 * (0.5 + 0.5 * np.sin(x * 0.75) * np.sin(y * 0.75)) + 0.07 * fbm(h, w, 30, seed, 3)
    img *= (1 + 0.16 * (weave - 0.9))[..., None]
    # pinstripes (slightly irregular hand-painted)
    wob = 2.0 * np.sin(y * 0.021 + 1.3) + 1.2 * np.sin(y * 0.05)
    sx = ((x + wob) % 34.0)
    s = np.exp(-((sx - 17) / 1.9) ** 2)
    s *= 0.65 + 0.35 * norm01(fbm(h, w, 18, seed + 2, 2))
    img = mix(img, np.array(stripe, np.float32) / 255, 0.72 * s)
    # lighter painted dabs + deep folds
    dabs(img, 90, seed + 3, [np.array(base, np.float32) / 255 * 1.35, np.array(base) / 255 * 0.62,
                             np.array([52, 116, 130], np.float32) / 255],
         radius=(6, 26), elong=(1.8, 3.6), alpha=(0.10, 0.28), angle=(-6, 6), soft=True)
    img *= (1 + 0.09 * fbm(h, w, 70, seed + 5, 2))[..., None]
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_waistcoat(w=512, h=512, seed=22):
    base = np.array([196, 138, 42], np.float32) / 255
    img = np.ones((h, w, 3), np.float32) * base
    y, x = grid(h, w)
    # herringbone weave
    hb = ((x + y) % 16 < 8) * 1.0
    hb2 = ((x - y) % 16 < 8) * 1.0
    row = ((y // 12) % 2)
    weave = 0.5 + 0.5 * (hb * row + hb2 * (1 - row))
    img *= (0.84 + 0.26 * weave)[..., None]
    # brocade diamonds
    cx, cy = (x % 64) - 32, (y % 64) - 32
    dia = (np.abs(cx) + np.abs(cy))
    dm = np.exp(-((dia - 22) / 2.6) ** 2) + 0.7 * np.exp(-(dia / 5.0) ** 2)
    img = mix(img, np.array([120, 72, 24], np.float32) / 255, 0.5 * dm)
    img = mix(img, np.array([238, 196, 92], np.float32) / 255, 0.4 * np.exp(-((dia - 14) / 2.0) ** 2))
    img *= (1 + 0.10 * fbm(h, w, 40, seed + 2, 3))[..., None]
    dabs(img, 60, seed + 4, [base * 1.25, base * 0.68, np.array([230, 176, 72]) / 255],
         radius=(6, 22), elong=(1.6, 3), alpha=(0.10, 0.26), angle=(-30, 30), soft=True)
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_shirt(w=512, h=512, seed=23):
    base = np.array([240, 230, 208], np.float32) / 255
    img = np.ones((h, w, 3), np.float32) * base
    y, x = grid(h, w)
    img *= (0.94 + 0.05 * np.sin(x * 0.5) * 0.4 + 0.07 * fbm(h, w, 34, seed, 3))[..., None]
    # faint pencil stripes
    img = mix(img, np.array([206, 196, 190], np.float32) / 255, 0.25 * np.exp(-(((x % 26) - 13) / 1.6) ** 2))
    # folds painted
    fold = 0.5 + 0.5 * np.sin(x * 0.06 + 1.8 * np.sin(y * 0.02))
    img *= (0.90 + 0.12 * fold)[..., None]
    dabs(img, 40, seed + 2, [np.array([222, 212, 198]) / 255, np.array([196, 182, 172]) / 255],
         radius=(8, 30), elong=(2, 4), alpha=(0.10, 0.22), angle=(84, 96), soft=True)
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_tie(w=256, h=768, seed=24):
    base = np.array([22, 36, 74], np.float32) / 255
    img = np.ones((h, w, 3), np.float32) * base
    y, x = grid(h, w)
    # silk diagonal sheen
    sheen = 0.5 + 0.5 * np.sin((x * 0.9 + y * 0.35) * 0.06)
    img *= (0.82 + 0.42 * sheen ** 2)[..., None]
    img *= (1 + 0.10 * fbm(h, w, 26, seed, 3))[..., None]
    img = mix(img, np.array([128, 62, 140], np.float32) / 255, 0.22 * np.exp(-((x - w * 0.5) / 90.0) ** 2))
    # gold edges
    img = mix(img, np.array([222, 170, 72], np.float32) / 255,
              0.9 * np.exp(-((x - 12) / 3.0) ** 2) + 0.9 * np.exp(-((x - (w - 12)) / 3.0) ** 2))
    # hand painted lettering
    pil = Image.fromarray(to_img(img))
    d = ImageDraw.Draw(pil)
    f = ImageFont.truetype(FONT_B, 54)
    lines = ["NO", "PLANS", "TODAY"]
    for i, t in enumerate(lines):
        d.text((w // 2, 260 + i * 86), t, font=f, anchor="mm", fill=(246, 228, 176), stroke_width=1,
               stroke_fill=(246, 228, 176))
    # little star flourishes
    for yy in (170, 610):
        d.regular_polygon((w // 2, yy, 13), 4, rotation=0, fill=(232, 182, 84))
        d.line((40, yy, w // 2 - 24, yy), fill=(224, 176, 84), width=3)
        d.line((w // 2 + 24, yy, w - 40, yy), fill=(224, 176, 84), width=3)
    img = np.asarray(pil).astype(np.float32) / 255
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_satin(w=512, h=512, base=(14, 128, 110), hi=(72, 208, 178), deep=(8, 66, 68), gold=(224, 178, 76), seed=25):
    img = np.ones((h, w, 3), np.float32) * (np.array(base, np.float32) / 255)
    y, x = grid(h, w)
    # broad drapery folds following curved verticals
    phase = x * 0.028 + 0.55 * np.sin(y * 0.012 + x * 0.006) + 0.3 * np.sin(x * 0.07 + y * 0.02)
    fold = 0.5 + 0.5 * np.sin(phase * 2.0)
    spec = fold ** 3
    img = mix(np.array(deep, np.float32) / 255, img, 0.45 + 0.55 * fold[..., None])
    img = mix(img, np.array(hi, np.float32) / 255, 0.55 * spec)
    # fine satin sheen streaks
    streak = norm01(fbm(h, w, 60, seed + 2, 3))
    img *= (0.92 + 0.16 * streak)[..., None]
    dabs(img, 70, seed + 4, [np.array(hi) / 255, np.array(deep) / 255, np.array(base) / 255 * 1.15],
         radius=(5, 18), elong=(3.0, 6.0), alpha=(0.08, 0.24), angle=(84, 100), soft=True)
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_goldtrim(w=512, h=96, seed=26):
    img = np.ones((h, w, 3), np.float32) * (np.array([18, 118, 104], np.float32) / 255)
    y, x = grid(h, w)
    # woven gold greek-key band
    key = np.zeros((h, w), np.float32)
    band = np.exp(-((y - h * 0.5) / (h * 0.30)) ** 4)
    pat = ((x // 16) % 4)
    key = np.where(pat == 0, 1.0, key)
    key = np.where(((x % 16) < 5) & (pat != 2), 1.0, key)
    key = np.where((y > h * 0.30) & (y < h * 0.42) & (pat != 2), 1.0, key)
    key = np.where((y > h * 0.58) & (y < h * 0.70) & (pat == 0), 1.0, key)
    key = cv2.GaussianBlur(key, (0, 0), 1.2) * band
    g = np.array([236, 190, 88], np.float32) / 255
    g2 = np.array([172, 118, 40], np.float32) / 255
    img = mix(img, g2, 0.85 * band * 0.35)
    img = mix(img, g, 0.92 * np.clip(key, 0, 1))
    for yy in (h * 0.14, h * 0.86):
        img = mix(img, g, 0.9 * np.exp(-((y - yy) / 3.0) ** 2))
    img *= (0.92 + 0.14 * norm01(fbm(h, w, 20, seed, 3)))[..., None]
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_hair(w=512, h=512, base=(74, 40, 24), mid=(122, 68, 34), hi=(184, 112, 54), dark=(34, 18, 14), seed=27,
               strands=150, waves=1.0):
    """Hair card texture: long flowing strands top→bottom with glossy highlight bands."""
    r = R(seed)
    y, x = grid(h, w)
    img = np.ones((h, w, 3), np.float32) * (np.array(base, np.float32) / 255)
    # vertically stretched mass noise so features flow downward
    n = norm01(fbm(max(16, h // 3), max(8, w // 10), 26, seed + 1, 3))
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    off = n * 52 + 9 * np.sin(y * 0.009 + 0.6) + 4 * np.sin(y * 0.023 + 1.9)
    sx = ((x + off) % w) / w
    s1 = 0.5 + 0.5 * np.sin(sx * 2 * np.pi * 30 + 1.4 * np.sin(sx * 2 * np.pi * 3))
    s2 = 0.5 + 0.5 * np.sin(sx * 2 * np.pi * 57 + 2.0)
    val = 0.40 + 0.34 * s1 + 0.14 * s2 + 0.12 * (n - 0.5)
    val = np.clip(val * 1.45, 0, 1)
    img = mix(np.array(dark, np.float32) / 255, np.array(mid, np.float32) / 255, val)
    # glossy highlight bands: a broad one across the upper third and a faint lower one
    band = np.exp(-((y / h - 0.28) / 0.15) ** 2) + 0.30 * np.exp(-((y / h - 0.80) / 0.10) ** 2)
    band *= 0.45 + 0.55 * (0.5 + 0.5 * np.sin(sx * 2 * np.pi * 13 + 0.8))
    img = mix(img, np.array(hi, np.float32) / 255, 0.62 * smooth((band - 0.22) / 0.55))
    # deep recess strands
    img = mix(img, np.array(dark, np.float32) / 255, 0.55 * smooth((0.32 - val) / 0.26))
    # individual flowing strokes (mostly vertical)
    for i in range(strands):
        x0 = r.uniform(0, w); y0 = r.uniform(-20, h); L = r.uniform(45, 160)
        dxs = r.uniform(-9, 9)
        c = [hi, mid, dark, mid, hi, base][r.integers(6)]
        c = np.array(c, np.float32) / 255 * r.uniform(0.62, 1.12)
        m = np.zeros((h, w), np.float32)
        cv2.line(m, (int(x0), int(y0)), (int(x0 + dxs), int(y0 + L)), float(r.uniform(0.25, 0.62)),
                 int(r.integers(1, 4)), cv2.LINE_AA)
        img = mix(img, c, np.clip(m, 0, 1))
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_frosting(w=512, h=512, seed=28, base=(250, 232, 204), shade=(214, 160, 140), hi=(255, 250, 232),
                   pink=(238, 130, 136), gold=(228, 172, 72)):
    """Wedding-cake buttercream: piped swags, rosettes, pearls and pink glaze dabs."""
    r = R(seed)
    img = np.ones((h, w, 3), np.float32) * (np.array(base, np.float32) / 255)
    y, x = grid(h, w)
    # soft spatula sweep marks
    dabs(img, 70, seed + 1, [np.array(shade) / 255, np.array(hi) / 255, np.array(base) / 255],
         radius=(12, 40), elong=(1.8, 3.6), alpha=(0.12, 0.26), angle=(-12, 12), soft=True)
    # piped swags: repeating arcs along x
    period = 128.0
    u = ((x % period) / period) * 2 - 1          # -1..1
    arc = 22 * np.cos(u * np.pi * 0.5)
    for row, yy in enumerate((h * 0.27, h * 0.77)):
        cen = yy + arc * (1 if row == 0 else -1)
        dist = y - cen
        # thick cream rope
        sw = np.exp(-(dist / 9.0) ** 2)
        # pink icing drizzle on top of rope
        sw_p = np.exp(-((dist + 3.0) / 4.5) ** 2)
        img = mix(img, np.array(hi) / 255, 0.70 * sw)
        img = mix(img, np.array(pink) / 255, 0.80 * sw_p * (0.65 + 0.35 * np.sin(x * 0.35)))
        # painted shadow under rope & highlight above
        img = mix(img, np.array(shade) / 255, 0.72 * np.exp(-((dist - 12.0) / 4.0) ** 2))
        img = mix(img, np.array(hi) / 255, 0.55 * np.exp(-((dist + 10.0) / 2.6) ** 2))
        # rosettes at swag joints
        for j in range(int(w // period) + 1):
            jx = j * period
            ry = yy + (-20 if row == 0 else 20)
            d = np.hypot(x - jx, (y - ry) * 1.05)
            sw_ro = np.exp(-(d / 17.0) ** 2)
            ang = np.arctan2(y - ry, x - jx)
            swirl = 0.5 + 0.5 * np.sin(ang * 2.0 + d * 0.42)
            img = mix(img, np.array(hi) / 255, 0.78 * sw_ro)
            img = mix(img, np.array(pink) / 255, 0.62 * sw_ro * swirl)
            img = mix(img, np.array(shade) / 255, 0.70 * np.exp(-((d - 15.5) / 3.0) ** 2))
            img = mix(img, np.array(gold) / 255, 0.9 * np.exp(-(d / 4.2) ** 2))
    # pearl dots along top / middle / bottom
    for yy in (h * 0.055, h * 0.52, h * 0.97):
        d = np.hypot(((x + 16) % 32) - 16, y - yy)
        p = np.exp(-(d / 6.0) ** 2)
        img = mix(img, np.array(gold) / 255, 0.95 * p)
        img = mix(img, np.array([120, 70, 30]) / 255, 0.55 * np.exp(-((d - 5.0) / 1.8) ** 2))
        img = mix(img, np.array(hi) / 255, 0.8 * np.exp(-(np.hypot(((x + 16) % 32) - 17.5, y - yy + 1.8) / 2.2) ** 2))
    img *= (1 + 0.06 * fbm(h, w, 50, seed + 3, 2))[..., None]
    img = mix(img, np.array(shade) / 255, 0.35 * smooth((0.35 - norm01(fbm(h, w, 90, seed + 5, 2))) / 0.2))
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_cake_side(w=512, h=256, seed=29):
    """Slice cross-section: sponge, cream, strawberry layers."""
    img = np.ones((h, w, 3), np.float32) * (np.array([255, 238, 208], np.float32) / 255)
    y, x = grid(h, w)
    layers = [(0.06, 0.22, (228, 162, 84)), (0.22, 0.34, (252, 236, 204)), (0.34, 0.40, (214, 52, 62)),
              (0.40, 0.56, (228, 162, 84)), (0.56, 0.68, (252, 236, 204)), (0.68, 0.74, (214, 52, 62)),
              (0.74, 0.90, (228, 162, 84)), (0.90, 1.0, (252, 236, 204))]
    for a, b, c in layers:
        m = (y >= a * h) & (y < b * h)
        img[m] = np.array(c, np.float32) / 255
    # sponge pores & berry chunks
    r = R(seed)
    for i in range(180):
        cx, cy = r.uniform(0, w), r.uniform(0, h)
        rr = r.uniform(1.5, 5.0)
        colr = r.choice([0.82, 1.08, 0.9])
        m = np.exp(-(((x - cx) / rr) ** 2 + ((y - cy) / rr) ** 2))
        img = mix(img, img * colr, 0.55 * m)
    for yy in (0.37, 0.71):
        for i in range(14):
            cx = r.uniform(0, w); cy = yy * h + r.uniform(-6, 6)
            m = np.exp(-(((x - cx) / 6) ** 2 + ((y - cy) / 5) ** 2))
            img = mix(img, np.array([190, 30, 44], np.float32) / 255, 0.8 * m)
    # soft shading at bottom & painted outline along layers
    img *= (1 - 0.18 * smooth((y / h - 0.85) / 0.15))[..., None]
    for yy in [0.22, 0.34, 0.56, 0.68, 0.90]:
        img *= (1 - 0.35 * np.exp(-(((y - yy * h) / 2.2) ** 2)))[..., None]
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_plate(w=256, seed=30):
    img = np.ones((w, w, 3), np.float32) * (np.array([248, 240, 222], np.float32) / 255)
    y, x = np.mgrid[:w, :w].astype(np.float32)
    r = np.hypot(x - w / 2, y - w / 2) / (w / 2)
    a = np.arctan2(y - w / 2, x - w / 2)
    img = mix(img, np.array([236, 224, 200], np.float32) / 255, 0.6 * smooth((r - 0.62) / 0.3))
    gold = np.array([214, 166, 72], np.float32) / 255
    blue = np.array([46, 86, 152], np.float32) / 255
    img = mix(img, gold, 0.95 * np.exp(-((r - 0.86) / 0.035) ** 2))
    img = mix(img, blue, 0.85 * np.exp(-((r - 0.77) / 0.035) ** 2))
    # scalloped blue dots on rim
    dots = np.exp(-(((np.sin(a * 16)) ** 2) * 0.0 + ((r - 0.70) / 0.045) ** 2)) * (0.5 + 0.5 * np.sin(a * 24))
    img = mix(img, gold, 0.8 * np.clip(dots ** 2, 0, 1))
    img *= (0.95 + 0.06 * fbm(w, w, 22, seed, 2))[..., None]
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_strawberry(w=128, h=128, seed=31):
    y, x = grid(h, w)
    img = np.ones((h, w, 3), np.float32) * (np.array([214, 34, 46], np.float32) / 255)
    nx, ny = (x / w - 0.5) * 2, (y / h - 0.5) * 2
    # rounded shading: highlight upper-left, deep shadow lower-right
    shade = 0.72 + 0.42 * np.exp(-(((nx + 0.30) / 0.55) ** 2 + ((ny + 0.35) / 0.5) ** 2))
    img *= shade[..., None]
    img = mix(img, np.array([255, 140, 120], np.float32) / 255, 0.5 * np.exp(-(((nx + 0.34) / 0.22) ** 2 + ((ny + 0.36) / 0.18) ** 2)))
    # seeds in a grid pattern
    sx = ((x + (y // 14) * 7) % 14) - 7
    sy = (y % 14) - 7
    seed = np.exp(-((sx / 1.6) ** 2 + (sy / 2.2) ** 2))
    img = mix(img, np.array([255, 220, 120], np.float32) / 255, 0.75 * seed)
    img = mix(img, np.array([120, 12, 22], np.float32) / 255, 0.5 * np.roll(np.roll(seed, 2, axis=1), 2, axis=0))
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_window(w=256, h=384, seed=32):
    """Warm glowing interior behind a window: ruby drapes, pendant lamp, sideboard with vase and bottle."""
    y, x = grid(h, w)
    img = np.zeros((h, w, 3), np.float32)
    img[:] = np.array([196, 104, 52], np.float32) / 255
    lampx, lampy = w * 0.56, h * 0.44
    d = np.hypot((x - lampx) / (w * 0.50), (y - lampy) / (h * 0.34))
    img = mix(img, np.array([255, 190, 90], np.float32) / 255, 0.9 * np.exp(-d * d * 1.7))
    img = mix(img, np.array([255, 238, 180], np.float32) / 255, 0.92 * np.exp(-d * d * 5.5))
    im = Image.fromarray(to_img(np.clip(img, 0, 1))).convert("RGBA")
    d0 = ImageDraw.Draw(im)
    # deep ruby curtains with wavy inner edges, gathered with a tie at 62% height
    for side in (0, 1):
        pts = []
        n = 24
        for i in range(n + 1):
            t = i / n
            yy = t * h
            waist = 0.20 * np.exp(-((t - 0.62) / 0.10) ** 2)
            width = (0.30 + 0.05 * np.sin(t * 7.0) - waist) * w
            xx = width if side == 0 else w - width
            pts.append((xx, yy))
        poly = [(0 if side == 0 else w, 0)] + pts + [(0 if side == 0 else w, h)]
        d0.polygon(poly, fill=(132, 30, 44, 255))
        for k in range(1, 4):
            pp = []
            for i in range(n + 1):
                t = i / n
                yy = t * h
                waist = 0.20 * np.exp(-((t - 0.62) / 0.10) ** 2)
                width = (0.30 + 0.05 * np.sin(t * 7.0) - waist) * w
                xx = width * (1 - k * 0.22) if side == 0 else w - width * (1 - k * 0.22)
                pp.append((xx, yy))
            d0.line(pp, fill=(196, 74, 62, 255) if k % 2 else (96, 20, 40, 255), width=4)
    # valance: scalloped top with gold trim
    for k in range(4):
        cx = w * (k + 0.5) / 4
        d0.ellipse((cx - w / 8 - 4, -h * 0.06, cx + w / 8 + 4, h * 0.12), fill=(112, 26, 42, 255))
        d0.arc((cx - w / 8 - 4, -h * 0.06, cx + w / 8 + 4, h * 0.12), 20, 160, fill=(226, 172, 84, 255), width=4)
    # pendant lamp
    d0.line([(lampx, 0), (lampx, lampy - 30)], fill=(64, 30, 24, 255), width=4)
    d0.polygon([(lampx - 34, lampy - 4), (lampx + 34, lampy - 4), (lampx + 16, lampy - 36), (lampx - 16, lampy - 36)],
               fill=(176, 54, 46, 255), outline=(84, 24, 24, 255))
    d0.arc((lampx - 34, lampy - 14, lampx + 34, lampy + 10), 0, 180, fill=(255, 218, 130, 255), width=5)
    # sideboard + vase + bottle + fruit bowl silhouettes near the bottom
    d0.rectangle((0, h * 0.84, w, h), fill=(104, 50, 32, 255))
    d0.rectangle((0, h * 0.84, w, h * 0.865), fill=(190, 110, 58, 255))
    vx, vb = w * 0.34, h * 0.84
    d0.ellipse((vx - 20, vb - 46, vx + 20, vb + 2), fill=(58, 74, 66, 255))
    d0.rectangle((vx - 9, vb - 58, vx + 9, vb - 40), fill=(58, 74, 66, 255))
    for k, (ax, ay) in enumerate([(vx - 26, vb - 86), (vx, vb - 100), (vx + 24, vb - 80), (vx - 14, vb - 98)]):
        d0.line([(vx, vb - 54), (ax, ay)], fill=(60, 86, 54, 255), width=3)
        d0.ellipse((ax - 9, ay - 9, ax + 9, ay + 9), fill=(196, 60, 58, 255) if k % 2 == 0 else (236, 150, 92, 255))
    bx = w * 0.82
    d0.rectangle((bx - 9, vb - 52, bx + 9, vb), fill=(42, 70, 52, 255))
    d0.rectangle((bx - 4, vb - 76, bx + 4, vb - 52), fill=(42, 70, 52, 255))
    d0.rectangle((bx - 6, vb - 36, bx + 6, vb - 18), fill=(228, 208, 156, 255))
    fx = w * 0.57
    d0.pieslice((fx - 30, vb - 34, fx + 30, vb + 8), 0, 180, fill=(130, 120, 160, 255))
    for k, ox in enumerate((-18, -4, 10, 20)):
        d0.ellipse((fx + ox - 10, vb - 34, fx + ox + 10, vb - 14), fill=(216, 84, 52, 255) if k % 2 else (236, 180, 64, 255))
    img = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    img = cv2.GaussianBlur(img, (0, 0), 0.7)
    img = mix(img, np.array([255, 214, 130], np.float32) / 255, 0.25 * np.exp(-d * d * 3.0))
    img *= (0.94 + 0.12 * fbm(h, w, 26, seed, 3))[..., None]
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_bulb(w=96, h=96, seed=33):
    y, x = grid(h, w)
    r = np.hypot((x - w / 2) / (w / 2), (y - h * 0.45) / (h * 0.5))
    img = np.ones((h, w, 3), np.float32) * (np.array([255, 168, 58], np.float32) / 255)
    img = mix(img, np.array([255, 226, 128], np.float32) / 255, 0.85 * smooth((0.8 - r) / 0.5))
    img = mix(img, np.array([255, 252, 232], np.float32) / 255, 0.9 * smooth((0.42 - r) / 0.25))
    return to_img(np.clip(img, 0, 1))


def paint_flame(w=64, h=128, seed=34):
    y, x = grid(h, w)
    img = np.ones((h, w, 3), np.float32) * (np.array([255, 120, 28], np.float32) / 255)
    core = np.exp(-(((x - w / 2) / (w * 0.26)) ** 2 + ((y - h * 0.62) / (h * 0.34)) ** 2))
    img = mix(img, np.array([255, 214, 90], np.float32) / 255, 0.85 * core)
    img = mix(img, np.array([255, 252, 224], np.float32) / 255, 0.9 * np.exp(-(((x - w / 2) / (w * 0.12)) ** 2 + ((y - h * 0.72) / (h * 0.2)) ** 2)))
    return to_img(np.clip(img, 0, 1))


def paint_label(w=256, h=384, seed=35, title="PROSECCO", sub="Villa Rosa"):
    img = np.ones((h, w, 3), np.float32) * (np.array([242, 228, 190], np.float32) / 255)
    pil = Image.fromarray(to_img(img)); d = ImageDraw.Draw(pil)
    d.rectangle((10, 10, w - 11, h - 11), outline=(160, 48, 44), width=6)
    d.rectangle((22, 22, w - 23, h - 23), outline=(206, 160, 72), width=3)
    d.ellipse((w // 2 - 46, 74, w // 2 + 46, 166), outline=(214, 152, 52), width=8)
    d.ellipse((w // 2 - 26, 94, w // 2 + 26, 146), fill=(246, 196, 72))
    for k in range(8):
        a = k * np.pi / 4
        d.line((w // 2 + 58 * np.cos(a), 120 + 58 * np.sin(a), w // 2 + 76 * np.cos(a), 120 + 76 * np.sin(a)),
               fill=(214, 152, 52), width=5)
    f = ImageFont.truetype(FONT_B, 36); d.text((w // 2, 216), title, font=f, anchor="mm", fill=(40, 62, 110))
    f2 = ImageFont.truetype(FONT_I, 34); d.text((w // 2, 262), sub, font=f2, anchor="mm", fill=(150, 54, 44))
    f3 = ImageFont.truetype(FONT_S, 19); d.text((w // 2, 320), "FRIZZANTE • DOLCE", font=f3, anchor="mm", fill=(90, 70, 52))
    img = np.asarray(pil).astype(np.float32) / 255
    img *= (0.94 + 0.1 * fbm(h, w, 24, seed, 2))[..., None]
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_bottle(w=256, h=512, seed=36):
    """Dark green glass with painted highlights."""
    y, x = grid(h, w)
    img = np.ones((h, w, 3), np.float32) * (np.array([24, 62, 44], np.float32) / 255)
    u = (x / w - 0.5) * 2
    img *= (0.65 + 0.5 * np.exp(-((u + 0.35) / 0.35) ** 2))[..., None]
    img = mix(img, np.array([96, 168, 110], np.float32) / 255, 0.55 * np.exp(-((u + 0.45) / 0.14) ** 2))
    img = mix(img, np.array([210, 236, 180], np.float32) / 255, 0.5 * np.exp(-((u + 0.45) / 0.05) ** 2))
    img *= (0.92 + 0.14 * norm01(fbm(h, w, 40, seed, 3)))[..., None]
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_placecard(w=256, h=160, seed=37):
    img = np.ones((h, w, 3), np.float32) * (np.array([246, 236, 210], np.float32) / 255)
    pil = Image.fromarray(to_img(img)); d = ImageDraw.Draw(pil)
    d.rectangle((8, 8, w - 9, h - 9), outline=(196, 60, 48), width=4)
    f = ImageFont.truetype(FONT_I, 54); d.text((w // 2 - 12, h // 2 - 10), "Auguri!", font=f, anchor="mm", fill=(176, 44, 38))
    d.ellipse((w - 56, h // 2 - 26, w - 34, h // 2 - 4), fill=(204, 52, 52)); d.ellipse((w - 42, h // 2 - 26, w - 20, h // 2 - 4), fill=(204, 52, 52))
    d.polygon([(w - 56, h // 2 - 16), (w - 20, h // 2 - 16), (w - 38, h // 2 + 10)], fill=(204, 52, 52))
    img = np.asarray(pil).astype(np.float32) / 255
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_leaves(w=384, h=384, seed=40, n=56, palette=((46, 96, 44), (78, 132, 54), (120, 160, 62), (32, 70, 42)),
                 outline=(28, 48, 28), stem=(96, 82, 44), leaf_len=(30, 70)):
    """RGBA leaf cluster card: dense painted leaves with midribs & dark outlines."""
    r = R(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = w * 0.5, h * 0.86
    for j in range(max(5, n // 6)):
        x, y = r.uniform(20, w - 20), r.uniform(20, h * 0.62)
        d.line([(cx, cy), (x, y)], stem + (255,), 5)
    for i in range(n):
        a = r.uniform(-np.pi, np.pi)
        dd = r.uniform(0.10, 0.47) * w
        x, y = cx + dd * np.cos(a) * 0.92, cy - abs(dd * np.sin(a)) * 0.86 - r.uniform(0, 18)
        y = float(np.clip(y, 22, h - 16)); x = float(np.clip(x, 16, w - 16))
        L = r.uniform(*leaf_len); Wd = L * r.uniform(0.36, 0.52)
        ang = np.arctan2(y - cy, x - cx) + r.uniform(-0.7, 0.7)
        col = np.array(palette[r.integers(len(palette))], np.float32) * r.uniform(0.82, 1.18)
        col = tuple(int(np.clip(c, 0, 255)) for c in col)
        dx, dy = np.cos(ang), np.sin(ang); px, py = -dy, dx
        pts = [(x - dx * L * 0.5, y - dy * L * 0.5),
               (x - dx * L * 0.15 + px * Wd, y - dy * L * 0.15 + py * Wd),
               (x + dx * L * 0.35 + px * Wd * 0.7, y + dy * L * 0.35 + py * Wd * 0.7),
               (x + dx * L * 0.55, y + dy * L * 0.55),
               (x + dx * L * 0.35 - px * Wd * 0.7, y + dy * L * 0.35 - py * Wd * 0.7),
               (x - dx * L * 0.15 - px * Wd, y - dy * L * 0.15 - py * Wd)]
        d.polygon(pts, fill=col + (255,), outline=outline + (255,))
        hi = tuple(int(min(255, c * 1.35 + 20)) for c in col)
        d.line([(x - dx * L * 0.48, y - dy * L * 0.48), (x + dx * L * 0.52, y + dy * L * 0.52)], fill=outline + (255,), width=2)
        d.line([(x - dx * L * 0.1, y - dy * L * 0.1), (x + dx * L * 0.45, y + dy * L * 0.45)], fill=hi + (255,), width=2)
    a = np.asarray(im).astype(np.float32) / 255
    rgb = chunks(a[..., :3], 2)
    a[..., :3] = rgb
    return to_img(a)


def paint_flowers(w=384, h=384, seed=50, petal=(226, 56, 48), petal2=(250, 110, 86), center=(250, 206, 84),
                  n=18, leaves=26, leafpal=((46, 96, 44), (88, 140, 58), (36, 76, 42)), radius=(22, 36)):
    """RGBA geranium / blossom cluster card."""
    r = R(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(leaves):
        x, y = r.uniform(22, w - 22), r.uniform(28, h - 22)
        L = r.uniform(30, 56); ang = r.uniform(-np.pi, np.pi)
        col = leafpal[r.integers(len(leafpal))]
        dx, dy = np.cos(ang), np.sin(ang); px, py = -dy, dx
        pts = [(x - dx * L * 0.5, y - dy * L * 0.5), (x + px * L * 0.42, y + py * L * 0.42),
               (x + dx * L * 0.5, y + dy * L * 0.5), (x - px * L * 0.42, y - py * L * 0.42)]
        d.polygon(pts, fill=col + (255,), outline=(26, 46, 26, 255))
        d.line([(x - dx * L * 0.45, y - dy * L * 0.45), (x + dx * L * 0.45, y + dy * L * 0.45)], fill=(24, 42, 24, 255), width=2)
    for i in range(n):
        x, y = r.uniform(44, w - 44), r.uniform(42, h - 42)
        rad = r.uniform(*radius)
        a0 = r.uniform(0, 2 * np.pi)
        c = np.array(petal if r.random() < 0.6 else petal2, np.float32) * r.uniform(0.85, 1.15)
        c = tuple(int(np.clip(v, 0, 255)) for v in c)
        for k in range(5):
            a = a0 + k * 2 * np.pi / 5
            px, py = x + rad * 0.62 * np.cos(a), y + rad * 0.62 * np.sin(a)
            d.ellipse((px - rad * 0.56, py - rad * 0.56, px + rad * 0.56, py + rad * 0.56), fill=c + (255,),
                      outline=(96, 22, 28, 255))
            hx, hy = x + rad * 0.82 * np.cos(a), y + rad * 0.82 * np.sin(a)
            d.ellipse((hx - rad * 0.24, hy - rad * 0.24, hx + rad * 0.24, hy + rad * 0.24), fill=tuple(min(255, int(v * 1.28 + 18)) for v in c) + (255,))
        d.ellipse((x - rad * 0.30, y - rad * 0.30, x + rad * 0.30, y + rad * 0.30), fill=center + (255,), outline=(120, 60, 20, 255))
    a = np.asarray(im).astype(np.float32) / 255
    a[..., :3] = chunks(a[..., :3], 2)
    return to_img(a)


def paint_wisteria(w=256, h=512, seed=60):
    """Hanging wisteria racemes with a few leaves (RGBA, top anchored)."""
    r = R(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    drops = [(w * 0.16, 0.92), (w * 0.34, 1.0), (w * 0.52, 0.90), (w * 0.70, 0.82), (w * 0.86, 0.72), (w * 0.44, 0.62)]
    for cx, L in drops:
        n = int(84 * L)
        for i in range(n):
            t = i / n
            y = 8 + t * (h * 0.94 * L)
            spread = (1 - t) ** 0.6 * 30 + 5
            x = cx + r.normal(0, spread * 0.55)
            col = np.array([150, 106, 214], np.float32) if r.random() < 0.55 else np.array([196, 164, 240], np.float32)
            col *= r.uniform(0.72, 1.16)
            rr = 9.0 + 3.5 * (1 - t) + r.uniform(-1.5, 1.5)
            d.ellipse((x - rr, y - rr * 0.82, x + rr, y + rr * 0.82), fill=tuple(int(c) for c in np.clip(col, 0, 255)) + (255,),
                      outline=(80, 50, 146, 255))
            d.ellipse((x - rr * 0.4, y - rr * 0.45, x + rr * 0.3, y + rr * 0.1), fill=(236, 222, 254, 255))
    for i in range(10):
        x, y = r.uniform(22, w - 22), r.uniform(14, 92)
        L = r.uniform(26, 44); ang = r.uniform(0.3, 2.8)
        col = (78, 128, 56) if i % 2 else (54, 102, 48)
        dx, dy = np.cos(ang), np.sin(ang); px, py = -dy, dx
        d.polygon([(x - dx * L * 0.5, y - dy * L * 0.5), (x + px * L * 0.36, y + py * L * 0.36),
                   (x + dx * L * 0.5, y + dy * L * 0.5), (x - px * L * 0.36, y - py * L * 0.36)],
                  fill=col + (255,), outline=(28, 50, 28, 255))
    a = np.asarray(im).astype(np.float32) / 255
    a[..., :3] = chunks(a[..., :3], 2)
    return to_img(a)
