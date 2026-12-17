"""Painted environment surfaces for the Villa Rosa loggia, in the reference's gouache / PS2-era manner."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from paintlib import *

FONT_B = "/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf"
FONT_I = "/usr/share/fonts/TTF/DejaVuSerif-Italic.ttf"
FONT_S = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"


def paint_stucco(w=512, h=512, base=(214, 164, 108), light=(244, 214, 158), dark=(126, 86, 66),
                 accent=(196, 132, 92), seed=1, cracks=10, chunky=2):
    r = R(seed)
    img = np.ones((h, w, 3), np.float32) * (np.array(base, np.float32) / 255)
    # broad trowel patches
    dabs(img, 70, seed + 1, [np.array(light) / 255, np.array(dark) / 255, np.array(accent) / 255],
         radius=(w * 0.04, w * 0.16), elong=(1.6, 3.4), alpha=(0.10, 0.30), angle=(-28, -4), soft=True)
    # fine plaster mottling
    f = fbm(h, w, 46, seed + 3, 4)
    img *= (1 + 0.075 * f + 0.045 * fbm(h, w, 12, seed + 4, 2))[..., None]
    # patches where old pink undercoat / brick shows through
    pm = norm01(fbm(h, w, 80, seed + 9, 3))
    patch = smooth((pm - 0.71) / 0.06)
    img = mix(img, np.array(accent, np.float32) / 255 * (0.9 + 0.2 * norm01(f)[..., None]), 0.55 * patch)
    edge = smooth((pm - 0.685) / 0.02) - smooth((pm - 0.71) / 0.02)
    img = mix(img, np.array(dark, np.float32) / 255 * 0.7, 0.45 * edge)
    # water stains streaks
    y, x = grid(h, w)
    streak = norm01(fbm(h, w, 70, seed + 12, 3))
    streak = cv2.resize(cv2.resize(streak, (w, max(2, h // 12)), interpolation=cv2.INTER_AREA), (w, h),
                        interpolation=cv2.INTER_LINEAR)
    streak *= norm01(fbm(h, w, 120, seed + 15, 2))
    img = mix(img, np.array(dark, np.float32) / 255 * 0.82, 0.28 * smooth((streak - 0.45) / 0.3))
    # cracks
    for i in range(cracks):
        x0, y0 = r.uniform(0, w), r.uniform(0, h)
        pts = [(x0, y0)]
        ang = r.uniform(0, 2 * np.pi)
        for j in range(r.integers(4, 12)):
            ang += r.uniform(-0.7, 0.7)
            L = r.uniform(8, 26)
            pts.append((pts[-1][0] + L * np.cos(ang), pts[-1][1] + L * np.sin(0.45 * ang) + L * 0.5 * np.sin(ang)))
        m = np.zeros((h, w), np.float32)
        cv2.polylines(m, [np.int32(np.round(pts))], False, 1.0, 1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 0.5)
        img = mix(img, np.array(dark, np.float32) / 255 * 0.55, 0.55 * m)
    if chunky > 1:
        img = chunks(img, chunky)
        img = dabs(img, 50, seed + 21, [np.array(light) / 255, np.array(base) / 255], radius=(3, 10),
                   elong=(1.5, 3), alpha=(0.10, 0.25))
    return to_img(np.clip(img, 0, 1))


def paint_stone(w=512, h=512, base=(186, 168, 140), light=(232, 214, 176), dark=(104, 92, 80),
                moss=(108, 122, 78), seed=2, block_stone=2):
    r = R(seed)
    img = np.ones((h, w, 3), np.float32) * (np.array(base, np.float32) / 255)
    dabs(img, 60, seed + 2, [np.array(light) / 255, np.array(dark) / 255, np.array(base) / 255 * 1.08],
         radius=(w * 0.03, w * 0.12), elong=(1.4, 2.8), alpha=(0.12, 0.32), angle=(-20, 30), soft=True)
    f = fbm(h, w, 34, seed + 4, 4)
    img *= (1 + 0.10 * f + 0.06 * fbm(h, w, 8, seed + 5, 2))[..., None]
    # chisel speckles & pores
    sp = norm01(fbm(h, w, 3, seed + 7, 1))
    img *= (1 - 0.22 * smooth((sp - 0.78) / 0.15))[..., None]
    # moss / lichen blotches
    mm = norm01(fbm(h, w, 60, seed + 9, 3))
    img = mix(img, np.array(moss, np.float32) / 255, 0.35 * smooth((mm - 0.72) / 0.12))
    if block_stone > 1:
        img = chunks(img, block_stone)
    return to_img(np.clip(img, 0, 1))


def paint_stoneblocks(w=512, h=512, base=(186, 168, 140), seed=3, rows=4, cols=3, chunky=2):
    """Irregular coursed limestone blocks with dark painted joints and per-block tint."""
    r = R(seed)
    img = paint_stone(w, h, base=base, seed=seed).astype(np.float32) / 255
    dy = h / rows
    lab = np.zeros((h, w), np.int32)
    tint_vals = {0: 0.0}
    cur = 1
    for ry in range(rows):
        yy0 = int(round(ry * dy)); yy1 = int(round((ry + 1) * dy))
        off = r.uniform(0, 1)
        edges = sorted([(off + c / cols) % 1.0 for c in range(cols)])
        xs = [0] + [int(e * w) for e in edges] + [w]
        for c in range(len(xs) - 1):
            xa, xb = xs[c], xs[c + 1]
            if xb <= xa + 2:
                continue
            lab[yy0:yy1, xa:xb] = cur
            tint_vals[cur] = r.uniform(-0.13, 0.13)
            cur += 1
    lut = np.zeros(cur, np.float32)
    for k, v in tint_vals.items():
        lut[k] = v
    tint = lut[lab]
    img *= (1 + tint)[..., None]
    seam = np.zeros((h, w), np.float32)
    seam[:, 1:] = np.maximum(seam[:, 1:], (lab[:, 1:] != lab[:, :-1]).astype(np.float32))
    seam[1:, :] = np.maximum(seam[1:, :], (lab[1:, :] != lab[:-1, :]).astype(np.float32))
    seam_d = cv2.dilate(seam, np.ones((3, 3), np.uint8))
    seam_s = cv2.GaussianBlur(seam_d, (0, 0), 0.9)
    hi = np.zeros_like(seam)
    hi[3:, 3:] = seam_d[:-3, :-3]
    sh = np.zeros_like(seam)
    sh[:-3, :-3] = seam_d[3:, 3:]
    img *= (1 + 0.22 * np.clip(hi - seam_d, 0, 1))[..., None]
    img *= (1 - 0.24 * np.clip(sh - seam_d, 0, 1))[..., None]
    img = mix(img, np.array([0.20, 0.15, 0.13], np.float32), 0.62 * seam_s)
    if chunky > 1:
        img = chunks(img, chunky)
    return to_img(np.clip(img, 0, 1))


def paint_rooftiles(w=512, h=256, seed=4):
    """Rows of hand-painted terracotta barrel tiles."""
    r = R(seed)
    img = np.ones((h, w, 3), np.float32) * (np.array([168, 88, 58], np.float32) / 255)
    rows = 3
    cols = 13
    rh, cw = h / rows, w / cols
    y, x = grid(h, w)
    cols_base = [(188, 96, 58), (206, 118, 72), (160, 78, 54), (218, 132, 84), (144, 72, 52), (196, 106, 66)]
    for j in range(rows + 1):
        y0 = int(j * rh)
        # dark gap under each row
        g = np.exp(-((y - y0) / 5.0) ** 2)
        img *= (1 - 0.55 * g)[..., None]
    for j in range(rows):
        off = (j % 2) * cw * 0.5
        for i in range(-1, cols + 1):
            cx = i * cw + off
            sel = (np.abs(x - cx) < cw / 2) & (y >= j * rh - 3) & (y < (j + 1) * rh)
            if not sel.any():
                continue
            u = ((x - cx) / (cw / 2))
            v = ((y - j * rh) / rh) - 0.5
            c = np.array(cols_base[r.integers(len(cols_base))], np.float32) / 255 * r.uniform(0.85, 1.15)
            shade = 0.68 + 0.55 * np.sqrt(np.clip(1 - u * u, 0, 1))     # round tile lit on top-left
            shade -= 0.38 * np.clip(u, 0, 1)                           # shadow side
            shade += 0.22 * np.exp(-((u - 0.25) / 0.16) ** 2)          # specular ridge
            shade -= 0.25 * smooth((v - 0.24) / 0.22)                  # under-lip shadow
            shade += 0.16 * smooth((v - 0.30) / 0.12) * 0.5
            tile = c * shade[..., None]
            img[sel] = tile[sel]
            # painted edge line
            ed = np.exp(-((np.abs(x - cx) - cw * 0.47) / 2.0) ** 2)
            img[sel] *= (1 - 0.35 * ed[sel])[..., None]
    img *= (1 + 0.10 * fbm(h, w, 16, seed + 3, 3))[..., None]
    dabs(img, 80, seed + 5, [(0.86, 0.56, 0.34), (0.48, 0.24, 0.18), (0.92, 0.68, 0.42)],
         radius=(3, 11), elong=(1.5, 2.8), alpha=(0.10, 0.3), angle=(-25, 25))
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_cobble(w=512, h=512, seed=5, n=60, chunky=2):
    r = R(seed)
    lab, d1, d2 = voronoi_cells(h, w, n, seed, wrap=True)
    edge = smooth((d2 - d1) / 5.0)         # 0 at joints → 1 inside stone
    joint = 1 - smooth((d1 - 1) / 5.0)
    y, x = grid(h, w)
    pal = np.array([[150, 124, 112], [166, 140, 120], [126, 112, 116], [176, 142, 108], [136, 118, 104],
                    [158, 134, 128], [120, 104, 110]], np.float32) / 255
    col = pal[lab % len(pal)] * r.uniform(0.86, 1.12, len(pal))[lab % len(pal)][..., None]
    # rounded stone shading: light upper-left, dark lower-right (computed from local offset to seed approx)
    gy, gx = np.gradient(d1)
    shade = 1.0 + 0.16 * (-gx - gy) * 1.6
    shade *= 0.72 + 0.38 * smooth(d1 / 22)
    img = col * shade[..., None]
    # painted dark grout with mossy / dusty variation
    grout = np.array([0.20, 0.15, 0.16], np.float32) * (0.8 + 0.5 * norm01(fbm(h, w, 12, seed + 2, 2))[..., None])
    img = mix(grout, img, np.clip(edge, 0, 1))
    # specular dabs & colour breakup
    img *= (1 + 0.13 * fbm(h, w, 40, seed + 8, 3) + 0.06 * fbm(h, w, 7, seed + 9, 2))[..., None]
    dabs(img, 120, seed + 11, [(0.72, 0.62, 0.54), (0.42, 0.36, 0.40), (0.82, 0.66, 0.48)],
         radius=(3, 10), elong=(1.4, 2.8), alpha=(0.10, 0.28), angle=(0, 180), soft=True)
    if chunky > 1:
        img = chunks(img, chunky)
    return to_img(np.clip(img, 0, 1))


def paint_parquet(w=512, h=512, seed=6):
    r = R(seed)
    img = np.ones((h, w, 3), np.float32) * (np.array([168, 104, 62], np.float32) / 255)
    y, x = grid(h, w)
    bw, bh = w // 4, h // 8
    # herringbone-ish planks: alternating horizontal / vertical boards with grain
    for j in range(8):
        for i in range(4):
            for k in range(2):
                y0, y1 = j * bh, (j + 1) * bh
                x0, x1 = i * bw, (i + 1) * bw
                if k == 1:
                    x0, x1 = i * bw + bw // 2, (i + 1) * bw + bw // 2 if i < 3 else w
                sel = (y >= y0) & (y < y1) & (x >= x0) & (x < x1)
                c = np.array([176, 108, 64], np.float32) / 255 * r.uniform(0.82, 1.14)
                u = (x - x0) / max(1, (x1 - x0)); v = (y - y0) / max(1, (y1 - y0))
                grain = 0.92 + 0.08 * np.sin(v * 40 + 3 * np.sin(u * 5 + j) + j * 2)
                grain += 0.05 * np.sin(u * 11 + v * 3 + i)
                seam = smooth((v * (y1 - y0)) / 2.0) * smooth(((1 - v) * (y1 - y0)) / 2.0)
                img[sel] = (c * (grain * (0.55 + 0.45 * seam))[..., None])[sel]
    # wood grain streaks & wear
    img *= (1 + 0.14 * fbm(h, w, 28, seed + 3, 3) + 0.06 * fbm(h, w, 5, seed + 4, 2))[..., None]
    dabs(img, 80, seed + 6, [(0.80, 0.52, 0.32), (0.36, 0.20, 0.14), (0.70, 0.44, 0.30)],
         radius=(4, 16), elong=(2.2, 4.5), alpha=(0.10, 0.28), angle=(-4, 4), soft=True)
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_wood(w=512, h=512, base=(120, 76, 44), dark=(54, 32, 22), light=(190, 132, 78),
               seed=7, planks=5, axis='h', chunky=2, paint_edges=None, grain_amp=1.0):
    r = R(seed)
    img = np.ones((h, w, 3), np.float32) * (np.array(base, np.float32) / 255)
    y, x = grid(h, w)
    # long grain: anisotropic noise (stretched along axis)
    if axis == 'h':
        fy = cv2.resize(fbm(h, w, 26, seed + 1, 4), (w, h))
        grain = fbm(h // 10 + 2, w, 18, seed + 2, 4)
        grain = cv2.resize(grain, (w, h), interpolation=cv2.INTER_CUBIC)
        lines = 0.5 + 0.5 * np.sin(y * 0.11 + 3.2 * grain + 0.6 * np.sin(x * 0.013))
    else:
        grain = fbm(h, w // 10 + 2, 18, seed + 2, 4)
        grain = cv2.resize(grain, (w, h), interpolation=cv2.INTER_CUBIC)
        lines = 0.5 + 0.5 * np.sin(x * 0.11 + 3.2 * grain + 0.6 * np.sin(y * 0.013))
    g = 0.86 + 0.26 * grain + 0.10 * lines
    img *= (0.86 + 0.22 * g)[..., None]
    # dabs along grain
    ang = (0, 8) if axis == 'h' else (82, 98)
    dabs(img, 70, seed + 4, [np.array(light) / 255, np.array(dark) / 255, np.array(base) / 255 * 1.12],
         radius=(3, 12), elong=(2.5, 5.5), alpha=(0.10, 0.34), angle=ang)
    # planks with dark seams & edge highlights
    if planks:
        for i in range(1, plans := planks):
            pos = i * (h if axis == 'h' else w) / plans + r.uniform(-2, 2)
            d = (y - pos) if axis == 'h' else (x - pos)
            img *= (1 - 0.62 * np.exp(-(d / 1.8) ** 4))[..., None]
            hi = np.exp(-((d - 3.6) / 1.6) ** 2)
            img += 0.10 * hi[..., None] * img
        # knots
        for i in range(max(1, plans - 2)):
            kx, ky = r.uniform(0.1, 0.9) * w, r.uniform(0.1, 0.9) * h
            if axis == 'v':
                kx, ky = ky, kx
            rr = np.hypot((x - kx) * 0.6, (y - ky) * 1.6)
            ring = np.exp(-(rr / 16) ** 2) * (0.6 + 0.4 * np.sin(rr * 0.7))
            img = mix(img, np.array(dark, np.float32) / 255 * 0.8, 0.55 * ring)
    if paint_edges is not None:
        # worn green/cream paint with chipped edges showing wood beneath
        pc = np.array(paint_edges, np.float32) / 255
        wear = norm01(fbm(h, w, 22, seed + 11, 4))
        pmask = smooth((wear - 0.18) / 0.08)
        painted = pc * (0.78 + 0.34 * g[..., None])
        img = mix(img, painted, 0.92 * pmask)
        # dark painted edges of chips
        chip_edge = smooth((wear - 0.14) / 0.02) - smooth((wear - 0.20) / 0.02)
        img = mix(img, np.array(dark, np.float32) / 255 * 0.6, 0.5 * np.clip(chip_edge, 0, 1))
    # scratches / painted dark strokes
    for i in range(14):
        x0, y0 = r.uniform(0, w), r.uniform(0, h)
        L = r.uniform(20, 110); a = r.uniform(-0.2, 0.2) + (0 if axis == 'h' else np.pi / 2)
        p0 = (x0, y0); p1 = (x0 + L * np.cos(a), y0 + L * np.sin(a))
        m = np.zeros((h, w), np.float32)
        cv2.line(m, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), 1.0, 1, cv2.LINE_AA)
        img = mix(img, np.array(light if i % 2 else dark, np.float32) / 255, 0.28 * m)
    if chunky > 1:
        img = chunks(img, chunky)
    return to_img(np.clip(img, 0, 1))


def paint_terracotta(w=512, h=512, base=(188, 102, 64), seed=8):
    r = R(seed)
    img = np.ones((h, w, 3), np.float32) * (np.array(base, np.float32) / 255)
    dabs(img, 60, seed + 1, [(0.86, 0.52, 0.34), (0.52, 0.26, 0.20), (0.92, 0.64, 0.42)],
         radius=(8, 40), elong=(1.4, 2.6), alpha=(0.12, 0.34), angle=(-10, 10), soft=True)
    img *= (1 + 0.10 * fbm(h, w, 30, seed + 3, 4))[..., None]
    # wheel throwing lines (horizontal)
    y, x = grid(h, w)
    img *= (1 + 0.045 * np.sin(y * 0.22 + 2.5 * np.sin(x * 0.02)))[..., None]
    # mineral bloom / white deposit & dark soil streaks
    bl = norm01(fbm(h, w, 55, seed + 5, 3))
    img = mix(img, np.array([0.86, 0.72, 0.60]), 0.28 * smooth((bl - 0.62) / 0.2))
    st = norm01(fbm(h, w, 14, seed + 8, 2))
    img = mix(img, np.array([0.32, 0.2, 0.16]), 0.25 * smooth((st - 0.7) / 0.15))
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_tablecloth(w=512, h=512, seed=9):
    """Ivory linen with one large hand-embroidered damask medallion and soft corner sprigs."""
    r = R(seed)
    img = np.ones((h, w, 3), np.float32) * (np.array([238, 226, 198], np.float32) / 255)
    y, x = grid(h, w)
    weave = 0.95 + 0.025 * np.sin(x * 1.1) * np.sin(y * 1.1) + 0.05 * fbm(h, w, 40, seed + 1, 3)
    img *= weave[..., None]
    fold = 0.93 + 0.08 * np.sin(x * 0.028 + 1.2 * np.sin(y * 0.014)) + 0.04 * np.sin((x + y) * 0.055)
    img *= fold[..., None]
    # pattern drawn at 2x, then softened
    S = 2
    def mask_from(fn):
        m = Image.new("L", (w * S, h * S), 0)
        dd = ImageDraw.Draw(m)
        fn(dd)
        m = m.resize((w, h), Image.LANCZOS)
        return np.asarray(m).astype(np.float32) / 255
    cx0, cy0 = w * S * 0.5, h * S * 0.5

    def rosette(dd, cx, cy, R0, col, wd):
        for k in range(8):
            a = k * np.pi / 4 + 0.39
            px, py = cx + R0 * 0.66 * np.cos(a), cy + R0 * 0.66 * np.sin(a)
            dd.ellipse((px - R0 * 0.24, py - R0 * 0.24, px + R0 * 0.24, py + R0 * 0.24), outline=col, width=wd)
        dd.ellipse((cx - R0 * 0.52, cy - R0 * 0.52, cx + R0 * 0.52, cy + R0 * 0.52), outline=col, width=wd)
        dd.ellipse((cx - R0 * 0.86, cy - R0 * 0.86, cx + R0 * 0.86, cy + R0 * 0.86), outline=col, width=max(2, wd - 2))
        dd.ellipse((cx - R0 * 0.16, cy - R0 * 0.16, cx + R0 * 0.16, cy + R0 * 0.16), fill=col)

    def draw_crimson(dd):
        col = 255
        rosette(dd, cx0, cy0, 150, col, 9)
        # four corner quarter-medallions
        for sx in (0, w * S):
            for sy in (0, h * S):
                rosette(dd, sx, sy, 132, col, 8)
        # connecting lozenges at edge midpoints
        for px, py in [(cx0 - 250, cy0), (cx0 + 250, cy0), (cx0, cy0 - 250), (cx0, cy0 + 250)]:
            dd.polygon([(px, py - 34), (px + 46, py), (px, py + 34), (px - 46, py)], outline=col, width=7)
            dd.ellipse((px - 12, py - 12, px + 12, py + 12), fill=col)

    def draw_gold(dd):
        col = 255
        dd.ellipse((cx0 - 104, cy0 - 104, cx0 + 104, cy0 + 104), outline=col, width=6)
        dd.ellipse((cx0 - 36, cy0 - 36, cx0 + 36, cy0 + 36), outline=col, width=6)
        for k in range(16):
            a = k * np.pi / 8
            px, py = cx0 + 180 * np.cos(a), cy0 + 180 * np.sin(a)
            dd.ellipse((px - 7, py - 7, px + 7, py + 7), fill=col)
        dd.rectangle((22 * S, 22 * S, w * S - 22 * S, h * S - 22 * S), outline=col, width=5)

    mc = mask_from(draw_crimson)
    mg = mask_from(draw_gold)
    mc = cv2.GaussianBlur(mc, (0, 0), 0.8)
    mg = cv2.GaussianBlur(mg, (0, 0), 0.8)
    img = mix(img, np.array([0.68, 0.20, 0.17]), 0.62 * mc)
    img = mix(img, np.array([0.82, 0.60, 0.24]), 0.68 * mg)
    img *= (1 + 0.06 * fbm(h, w, 80, seed + 2, 2))[..., None]
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_lace(w=512, h=256, seed=10):
    """Scalloped white lace trim (alpha-tested)."""
    y, x = grid(h, w)
    img = np.ones((h, w, 4), np.float32)
    img[..., :3] = np.array([240, 232, 212], np.float32) / 255
    # scallop edge at bottom (v=1 is bottom? remember v=0 row 0 top). Put solid at top, scallops bottom.
    n = 8
    ph = (x / w * n) % 1.0
    edge = h * (0.62 + 0.30 * np.sqrt(np.clip(1 - (2 * ph - 1) ** 2, 0, 1)))
    a = smooth((edge - y) / 4.0)
    # holes
    hole = np.exp(-(((x / w * n * 2) % 1.0 - 0.5) / 0.16) ** 2) * np.exp(-((y - h * 0.32) / (h * 0.16)) ** 2)
    hole += np.exp(-(((x / w * n) % 1.0 - 0.5) / 0.1) ** 2) * np.exp(-((y - h * 0.60) / (h * 0.10)) ** 2)
    a *= 1 - 0.95 * np.clip(hole, 0, 1)
    shade = 0.86 + 0.14 * (1 - y / h)
    img[..., :3] *= shade[..., None]
    img[..., 3] = a
    return to_img(img)


def paint_rug(w=512, h=512, seed=11):
    r = R(seed)
    img = np.ones((h, w, 3), np.float32) * (np.array([116, 32, 34], np.float32) / 255)
    y, x = grid(h, w)
    # borders
    def border(d, w1, c):
        m = np.exp(-((d) / w1) ** 4)
        return m
    d_edge = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    img[:] = np.where((d_edge < 44)[..., None], np.array([30, 56, 86], np.float32) / 255, img)
    img[:] = np.where(((d_edge < 38) & (d_edge > 30))[..., None], np.array([214, 168, 86], np.float32) / 255, img)
    img[:] = np.where(((d_edge < 16) & (d_edge > 10))[..., None], np.array([228, 216, 190], np.float32) / 255, img)
    # central medallions
    cx, cy = (x % 170) - 85, (y % 128) - 64
    dia = np.abs(cx) * 0.72 + np.abs(cy)
    img = mix(img, np.array([188, 132, 60]), np.exp(-((dia - 38) / 5) ** 2))
    img = mix(img, np.array([240, 226, 194]), np.exp(-((dia - 22) / 3) ** 2))
    img = mix(img, np.array([28, 92, 92]), np.exp(-((dia - 6) / 4) ** 2))
    # zigzag & dots
    zig = np.abs(((x + (y // 24) * 12) % 24) - 12)
    img = mix(img, np.array([232, 186, 104]), 0.7 * smooth((3 - zig) / 2) * (np.abs(y - 256) < 28))
    # wear + weave + chunky
    img *= (0.9 + 0.16 * fbm(h, w, 30, seed + 4, 3))[..., None]
    img *= (1 + 0.045 * np.sin(x * 1.3) * np.sin(y * 1.3))[..., None]
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_sky(w=512, h=1024, seed=12, bulbs=()):
    """Dusk sky gradient with stars, painterly clouds, moon and painted bulb glows."""
    r = R(seed)
    y, x = np.mgrid[:h, :w].astype(np.float32)
    v = y / (h - 1)
    top = np.array([12, 24, 74], np.float32) / 255
    mid = np.array([30, 42, 116], np.float32) / 255
    hor = np.array([96, 62, 116], np.float32) / 255
    img = np.zeros((h, w, 3), np.float32)
    img[:] = mix(mix(top, mid, smooth(v * 2.2)), hor, smooth((v - 0.45) / 0.6))
    # clouds: long horizontal strokes with lavender & rose highlights
    cl = fbm(h // 4, w // 2, 40, seed + 1, 4)
    cl = cv2.resize(cl, (w, h), interpolation=cv2.INTER_CUBIC)
    cl = norm01(cl)
    cloud = smooth((cl - 0.56) / 0.22) * smooth((0.95 - v) / 0.5)
    img = mix(img, np.array([140, 116, 172], np.float32) / 255, 0.32 * cloud)
    img = mix(img, np.array([70, 84, 160], np.float32) / 255, 0.35 * smooth((0.64 - cl) / 0.2) * smooth((0.9 - v) / 0.4))
    dabs(img, 50, seed + 3, [np.array([140, 120, 180]) / 255, np.array([60, 72, 150]) / 255, np.array([170, 130, 150]) / 255],
         radius=(10, 30), elong=(2.6, 5), alpha=(0.08, 0.22), angle=(-4, 4), soft=True)
    # stars
    for i in range(260):
        sx, sy = r.uniform(0, w), r.uniform(0, h * 0.72)
        rad = r.choice([0.6, 0.8, 1.0, 1.3, 1.8], p=[0.35, 0.3, 0.2, 0.1, 0.05])
        b = r.uniform(0.55, 1.0)
        col = np.array([1.0, r.uniform(0.86, 0.98), r.uniform(0.72, 0.95)], np.float32) * b
        g = np.exp(-(((x - sx) ** 2 + (y - sy) ** 2) / (rad * rad * 1.6)))
        img = np.maximum(img, mix(img, col, np.clip(g * 1.6, 0, 1)))
    # a few sparkle crosses
    for i in range(7):
        sx, sy = r.uniform(20, w - 20), r.uniform(20, h * 0.55)
        L = r.uniform(4, 8)
        g = np.exp(-(np.abs(x - sx) / 1.3) ** 2) * np.exp(-(np.abs(y - sy) / L) ** 2) + \
            np.exp(-(np.abs(y - sy) / 1.3) ** 2) * np.exp(-(np.abs(x - sx) / L) ** 2)
        img = mix(img, [1.0, 0.97, 0.86], np.clip(g, 0, 1))
    # moon (upper right): disc + halo + craters
    mx, my, mr = w * 0.72, h * 0.25, 58
    d = np.hypot(x - mx, y - my)
    halo = np.exp(-(d / (mr * 2.6)) ** 2)
    img = mix(img, np.array([112, 108, 176], np.float32) / 255, 0.55 * halo)
    halo2 = np.exp(-(d / (mr * 1.35)) ** 2)
    img = mix(img, np.array([214, 190, 176], np.float32) / 255, 0.55 * halo2)
    disc = smooth((mr - d) / 2.5)
    mcol = np.array([248, 232, 190], np.float32) / 255
    cr = norm01(fbm(256, 256, 24, seed + 9, 3))
    cr = cv2.resize(cr, (w, h), interpolation=cv2.INTER_CUBIC)
    mimg = mcol * (0.86 + 0.18 * cr[..., None])
    shade = 1 - 0.16 * np.clip((x - mx + (y - my) * 0.5) / mr, -1, 1)
    img = mix(img, np.clip(mimg * shade[..., None], 0, 1), disc)
    # painted glow halos at world-projected bulb positions (supplied as pixel coords, radius)
    for gx, gy, gr in bulbs:
        dd = np.hypot((x - gx) / gr, (y - gy) / gr)
        glow = np.exp(-dd * dd * 1.6)
        core = np.exp(-dd * dd * 6.0)
        img = mix(img, np.array([255, 196, 96], np.float32) / 255, 0.50 * glow)
        img = mix(img, np.array([255, 240, 180], np.float32) / 255, 0.65 * core)
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))


def paint_sign_villa(w=512, h=256, seed=13, text="VILLA ROSA"):
    """Painted ceramic tile plaque: cream glaze, cobalt border, lemon & leaf motif."""
    img = np.ones((h, w, 3), np.float32) * (np.array([238, 226, 196], np.float32) / 255)
    y, x = grid(h, w)
    # glaze mottling
    img *= (1 + 0.06 * fbm(h, w, 28, seed, 3))[..., None]
    pil = Image.fromarray(to_img(img))
    d = ImageDraw.Draw(pil)
    # border bands
    d.rectangle((10, 10, w - 11, h - 11), outline=(38, 78, 148), width=9)
    d.rectangle((24, 24, w - 25, h - 25), outline=(224, 168, 62), width=4)
    # corner rosettes
    for cx, cy in [(46, 46), (w - 46, 46), (46, h - 46), (w - 46, h - 46)]:
        for k in range(6):
            a = k * np.pi / 3
            d.ellipse((cx + 13 * np.cos(a) - 6, cy + 13 * np.sin(a) - 6, cx + 13 * np.cos(a) + 6, cy + 13 * np.sin(a) + 6),
                      fill=(226, 92, 68))
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=(246, 204, 84))
    # text
    f = ImageFont.truetype(FONT_B, 60)
    d.text((w // 2, h // 2 - 12), text, font=f, anchor="mm", fill=(30, 62, 136))
    f2 = ImageFont.truetype(FONT_I, 28)
    d.text((w // 2, h // 2 + 58), "— loggia & giardino —", font=f2, anchor="mm", fill=(142, 62, 46))
    # little lemon sprigs either side of subtext
    for side in (-1, 1):
        cx = w // 2 + side * 188
        d.line([(cx - 12, h // 2 + 62), (cx + 12, h // 2 + 38)], fill=(70, 110, 52), width=4)
        d.ellipse((cx - 26, h // 2 + 44, cx - 6, h // 2 + 60), fill=(240, 196, 62), outline=(142, 100, 30), width=2)
        d.ellipse((cx + 6, h // 2 + 38, cx + 26, h // 2 + 54), fill=(240, 196, 62), outline=(142, 100, 30), width=2)
    img = np.asarray(pil).astype(np.float32) / 255
    # tile grid lines & grout
    for gx in (w // 3, 2 * w // 3):
        img[:, gx - 1:gx + 2] *= 0.72
    img = mix(img, img * 0.82, np.exp(-(((y - h * 0.02) / 12) ** 2)) + np.exp(-(((y - h * 0.98) / 12) ** 2)))
    # painted glaze highlight
    img = mix(img, [1, 0.98, 0.9], 0.18 * np.exp(-(((x - w * 0.3) / (w * 0.35)) ** 2 + ((y - h * 0.2) / (h * 0.22)) ** 2)))
    img = chunks(img, 2)
    return to_img(np.clip(img, 0, 1))
