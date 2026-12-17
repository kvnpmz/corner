"""Painted surface maps for the room, table, window and props.

Each map is authored at a small, deliberate size and built from broad colour
patches plus visible brush dabs. Baked warm/cool light is painted straight
into the large surfaces, like a prelit set.
"""
import cv2 as cv
import numpy as np

from paintlib import (blur, clamp01, dab, fbm, gauss2, hx, lerp, mixc, norm01, ramp,
                      scatter_strokes, smooth, size, swirl_field, tooth, warp)

PI = np.pi


def wall(rng):
    W = H = 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    y, x = yy / H, xx / W
    # broad trowelled plaster patches, three values of ochre
    f1 = fbm(W, H, rng, [(120, 110, 0.9), (48, 44, 0.55), (18, 16, 0.28)])
    f2 = fbm(W, H, rng, [(90, 160, 0.8), (30, 52, 0.5), (10, 16, 0.25)])
    t = clamp01(0.5 + 0.5 * f1 + 0.16 * f2)
    plaster = ramp(t, [
        (0.0, hx("6f4a30")), (0.32, hx("96663d")), (0.58, hx("b27e4a")),
        (0.80, hx("c8945a")), (1.0, hx("d8aa6e")),
    ])
    # hue drift: cooler grey-pink patches and olive stains
    stain = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(70, 70, 0.9), (24, 30, 0.5)]))
    plaster = mixc(plaster, hx("8d7a62") * 1.02, 0.30 * smooth(0.56, 0.95, stain))
    olive = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(50, 44, 0.8), (16, 18, 0.5)]))
    plaster = mixc(plaster, hx("8a6b33"), 0.18 * smooth(0.62, 0.98, olive))

    img = plaster.copy()
    # trowel dabs: short arcs of lighter and darker plaster
    def colfn(px, py):
        base = plaster[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))]
        k = rng.choice([0.86, 0.92, 1.10, 1.18, 1.26])
        return base * k * rng.uniform(0.96, 1.04) * np.array([1.0, rng.uniform(0.94, 1.02), rng.uniform(0.86, 1.0)])
    scatter_strokes(img, rng, 640, (0, W), (0, H), (18, 78), (7, 28), (rng.uniform(-0.3, 0.3), 0.9),
                    colfn, alpha=(0.16, 0.46), soft=1.15, bristle=0.5)
    # broad diagonal trowel sweeps, lighter and darker plaster catching raking light
    def sweepcol(px, py):
        base = plaster[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))]
        k = rng.choice([0.78, 0.88, 1.16, 1.28])
        return base * k * np.array([1.02, rng.uniform(0.92, 1.0), rng.uniform(0.82, 0.94)])
    scatter_strokes(img, rng, 90, (-40, W + 40), (0, H), (60, 165), (12, 34), (rng.uniform(-0.75, 0.35), 0.7),
                    sweepcol, alpha=(0.14, 0.36), soft=1.3, bristle=0.6)
    # hairline cracks
    for _ in range(7):
        px, py = rng.uniform(30, W - 30), rng.uniform(20, H - 20)
        ang = rng.uniform(-0.7, 0.7)
        for i in range(rng.integers(14, 30)):
            ang += rng.normal(0, 0.35)
            dab(img, px, py, 3.2, 0.75, ang, hx("4a2f1f") * rng.uniform(0.8, 1.1), 0.5, 0.9)
            px += np.cos(ang) * 5.5
            py += np.sin(ang) * 5.5 * 0.8 + rng.normal(0, 0.7)
    # chipped / exposed stone near the bottom edge
    for _ in range(11):
        px, py = rng.uniform(0, W), rng.uniform(H * 0.86, H)
        w, h = rng.uniform(8, 26), rng.uniform(4, 11)
        col = rng.choice([hx("8b7a68"), hx("6e6053"), hx("a08a70")]) * rng.uniform(0.9, 1.1)
        dab(img, px, py, w, h, rng.normal(0, 0.3), col, 0.62, 0.9, 0.3, rng)

    # ---- painted light, in wall coordinates (x right, y down) ----
    # (image cols map x in [-0.55, 0.55]; rows map y in [1.06, 0.05];
    #  the window hole sits at cols 0.53-0.91, rows 0.31-0.80)
    # warm stove glow, left side behind the range; hot core near the frame edge
    glow = gauss2(W, H, 118, 345, 130, 135, x=xx, y=yy)
    img += glow[..., None] * np.array([0.60, 0.27, 0.025]) * (0.55 + 0.45 * t)[..., None]
    glow2 = gauss2(W, H, 36, 390, 92, 108, x=xx, y=yy)
    img += glow2[..., None] * np.array([0.50, 0.27, 0.045]) * (0.75 + 0.35 * f2)[..., None]
    glow3 = gauss2(W, H, 30, 415, 42, 50, x=xx, y=yy)
    img += glow3[..., None] * np.array([0.36, 0.24, 0.05])
    # soot plume climbing above the stove
    soot = gauss2(W, H, 130, 170, 48, 130, ang=0.10, x=xx, y=yy)
    img *= 1 - 0.44 * soot[..., None] * np.array([0.70, 0.78, 0.85])
    # cool window light spilling around the frame (left edge + right sliver)
    cool = gauss2(W, H, 262, 285, 72, 165, x=xx, y=yy) + 0.9 * gauss2(W, H, 492, 285, 38, 165, x=xx, y=yy)
    cool = np.clip(cool, 0, 1)
    img = mixc(img, img * np.array([0.62, 0.76, 1.10]) + np.array([0.0, 0.014, 0.06]), 0.66 * cool)
    # ceiling beam shadow at the top, floor shadow at the bottom
    img *= (1 - 0.44 * smooth(0.80, 1.0, y))[..., None]
    img *= (1 - 0.32 * smooth(0.20, 0.0, y))[..., None]
    # corners fall into warm darkness, left side deepest
    vig = 1 - 0.42 * ((x - 0.46) ** 2 * 2.6 + (y - 0.50) ** 2 * 1.9) - 0.10 * smooth(0.35, 0.0, x)
    img *= np.clip(vig, 0.42, 1.0)[..., None]
    img *= tooth(W, H, rng, 0.06, 1.7)[..., None]
    return clamp01(blur(img, 0.30) * 1.03)


def wood_table(rng):
    W, H = 512, 384
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    y, x = yy / H, xx / W
    base = ramp(clamp01(0.5 + 0.5 * fbm(W, H, rng, [(30, 180, 0.9), (12, 70, 0.6), (4, 22, 0.4)])), [
        (0.0, hx("5d3219")), (0.35, hx("834a23")), (0.62, hx("a5622c")), (0.85, hx("bd7937")),
        (1.0, hx("d09048")),
    ])
    img = base.copy()
    # four long planks with dark seams and staggered end joints
    seams = []
    for j, sy in enumerate([0.24, 0.50, 0.76]):
        sy += rng.uniform(-0.012, 0.012)
        seams.append(sy)
        img = mixc(img, img * 0.34, smooth(0.007, 0.0, np.abs(y - sy)) * 0.9)
        img += np.array([0.10, 0.055, 0.02]) * gauss2(W, H, W * 0.5, H * sy + 7, W, 3.4, x=xx, y=yy)[..., None]
        jx = rng.uniform(0.2, 0.8)
        img = mixc(img, img * 0.42, smooth(0.006, 0.0, np.abs(x - jx)) * smooth(0.11, 0.0, np.abs(y - (sy + 0.13))))
    # long grain strokes, warm and cool
    def grain(px, py):
        b = base[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))]
        k = rng.choice([0.74, 0.86, 1.08, 1.20, 1.32])
        return b * k * np.array([1.0, rng.uniform(0.9, 1.02), rng.uniform(0.8, 0.98)])
    scatter_strokes(img, rng, 620, (0, W), (0, H), (34, 150), (1.4, 5.2), (0.0, 0.10), grain,
                    alpha=(0.22, 0.52), soft=0.9, bristle=0.5)
    # knots
    for _ in range(5):
        kx, ky = rng.uniform(30, W - 30), rng.uniform(20, H - 20)
        for r in [5.0, 8.5, 12.5]:
            ang = np.linspace(0, 2 * PI, 18)
            for a in ang:
                dab(img, kx + np.cos(a) * r * 1.7, ky + np.sin(a) * r * 0.62, 4.2, 1.2, a * 0.9 + PI / 2,
                    hx("4a2a15") * rng.uniform(0.85, 1.15), 0.52, 0.95)
        dab(img, kx, ky, 6.5, 3.2, 0.0, hx("3d2212"), 0.85, 0.8)
    # lamp pool (right side near front, in table space) and cool window sheen (upper right)
    lamp = gauss2(W, H, W * 0.70, H * 0.60, W * 0.26, H * 0.34, x=xx, y=yy)
    img += lamp[..., None] * np.array([0.46, 0.235, 0.05])
    cool = gauss2(W, H, W * 0.82, H * 0.12, W * 0.25, H * 0.24, x=xx, y=yy)
    img = mixc(img, img * np.array([0.72, 0.82, 1.08]) + np.array([0.0, 0.01, 0.04]), 0.55 * cool)
    # foreground edge falls dark
    img *= (1 - 0.40 * smooth(0.68, 1.0, y))[..., None]
    img *= tooth(W, H, rng, 0.055, 1.5)[..., None]
    return clamp01(blur(img, 0.3) * 1.04)


def wood_dark(rng):
    W = H = 256
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = ramp(clamp01(0.5 + 0.5 * fbm(W, H, rng, [(26, 130, 0.9), (9, 44, 0.6), (3, 14, 0.35)])), [
        (0.0, hx("2c1a12")), (0.4, hx("4c2b1a")), (0.72, hx("6b3d22")), (1.0, hx("8a542c")),
    ])
    img = base.copy()
    scatter_strokes(img, rng, 340, (0, W), (0, H), (22, 90), (1.2, 4.0), (0.0, 0.08),
                    lambda px, py: base[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] * rng.choice([0.7, 0.88, 1.12, 1.3]),
                    alpha=(0.16, 0.4), soft=0.9, bristle=0.5)
    # worn highlights along edges of the texture
    img *= tooth(W, H, rng, 0.07, 1.5)[..., None]
    return clamp01(img * 1.06)


def knit(rng):
    """Cream chunky knit with a patterned teal / rust yoke. v runs cuff/waist -> shoulder."""
    W = H = 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cre = hx("e3cda4")
    teal = hx("1d565a")
    rust = hx("b04a27")
    dark = hx("5a3a22")
    # stitches: columns of V-ribs, rows slightly wavy
    colw = 13.0
    rib = np.sin(xx / colw * 2 * PI + 0.45 * np.sin(yy * 0.03)) * 0.5 + 0.5
    rowv = np.cos((yy * 1.0 + 0.6 * np.sin(xx / colw * 0.5)) / 5.2 * 2 * PI) * 0.5 + 0.5
    stitch = 0.55 * rib + 0.45 * rowv
    # vertical stripe pattern zones in v (image y=0 top = shoulder, y=1 bottom = waist)
    wob = 0.012 * np.sin(xx * 0.041 + 0.7) + 0.006 * np.sin(xx * 0.105 + yy * 0.02)
    yyn = yy / H + wob

    def zone(y0, y1, soft=0.011):
        return smooth(y0 - soft, y0 + soft, yyn) * (1 - smooth(y1 - soft, y1 + soft, yyn))
    bands = (
        zone(0.235, 0.305) + zone(0.335, 0.400) + zone(0.86, 0.905)
    )
    yoke_mid = zone(0.305, 0.335)
    # motif in the middle band: repeating rust diamonds
    du = (xx / 52.0) % 1.0
    dv = (yyn - 0.305) / 0.030
    diamond = np.clip(1.0 - (np.abs(du - 0.5) * 2 * 1.0 + np.abs(dv - 0.5) * 2 * 1.0), 0, 1)
    diamond = smooth(0.18, 0.32, diamond)
    img = np.ones((H, W, 3), np.float32) * cre
    img = mixc(img, img * 0.80 + dark * 0.22, (1 - stitch) * 0.55)          # yarn valleys
    img = mixc(img, img * 1.10 + np.array([0.02, 0.015, 0.0]), (stitch ** 3) * 0.30)
    img = mixc(img, teal * (0.82 + 0.34 * stitch[..., None]), clamp01(bands))
    img = mixc(img, cre * (0.86 + 0.22 * stitch[..., None]), clamp01(yoke_mid))
    img = mixc(img, rust * (0.80 + 0.36 * stitch[..., None]), clamp01(yoke_mid) * diamond)
    # fuzzy band edges: smear a little vertically/horizontally
    img = mixc(img, blur(img, 1.1), 0.35)
    # painted yarn strokes & mottling (breaks the regularity)
    def yarn(px, py):
        base = img[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))]
        return base * rng.uniform(0.86, 1.16)
    scatter_strokes(img, rng, 520, (0, W), (0, H), (10, 42), (2.5, 8.0), (PI / 2, 0.25), yarn,
                    alpha=(0.20, 0.46), soft=1.0, bristle=0.3)
    shade = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(110, 140, 0.9), (40, 50, 0.6), (14, 18, 0.35)]))
    img *= 0.80 + 0.40 * shade[..., None]
    img = mixc(img, img * 0.84, (1 - shade) * 0.20)
    img *= tooth(W, H, rng, 0.06, 1.9)[..., None]
    return clamp01(img * 1.02)


def knit_teal(rng):
    W = H = 256
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    colw = 11.0
    rib = np.sin(xx / colw * 2 * PI + 0.5 * np.sin(yy * 0.035)) * 0.5 + 0.5
    rowv = np.cos(yy / 4.6 * 2 * PI) * 0.5 + 0.5
    stitch = 0.55 * rib + 0.45 * rowv
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(64, 70, 0.9), (20, 26, 0.5)]))
    img = ramp(t, [(0.0, hx("14383f")), (0.5, hx("1f5a5e")), (1.0, hx("347a76"))])
    img = mixc(img, img * 0.64, (1 - stitch) * 0.6)
    img = mixc(img, img * 1.25 + np.array([0.01, 0.04, 0.035]), (stitch ** 3) * 0.34)
    scatter_strokes(img, rng, 220, (0, W), (0, H), (8, 30), (1.6, 4.0), (PI / 2, 0.25),
                    lambda px, py: img[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] * rng.uniform(0.82, 1.22),
                    alpha=(0.14, 0.34), soft=1.0, bristle=0.25)
    img *= tooth(W, H, rng, 0.05, 1.8)[..., None]
    return clamp01(img * 1.03)


def runner(rng):
    """Folk table runner: berry red ground, cream and ochre stitched motifs."""
    W = H = 256
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(90, 90, 0.8), (28, 30, 0.5)]))
    img = ramp(t, [(0.0, hx("521720")), (0.45, hx("76202a")), (0.8, hx("8e2b31")), (1.0, hx("a63a38"))])
    cream = hx("ecd6a8")
    ochre = hx("dba046")
    teal = hx("275d5b")
    # woven horizontal stitch texture
    weave = (np.sin(xx * 1.35) * np.sin(yy * 1.35) * 0.5 + 0.5)
    img *= 0.88 + 0.20 * weave[..., None]
    lay = np.zeros((H, W), np.float32)
    # border bands (along u, near top/bottom edges)
    for y0 in [0.055, 0.105, 0.895, 0.945]:
        band = gauss2(W, H, W * 0.5, H * y0, W * 0.7, 2.3, x=xx, y=yy)
        img = mixc(img, ochre, clamp01(band * 1.5) * 0.85) if y0 < 0.6 else img
    # top motif: diamonds & crosses row
    for row_y in [0.18, 0.82]:
        a = np.abs(((u * 9.0) % 1.0) - 0.5) * 2
        b = np.abs(((v + row_y) % 1.0) / 0.075 - 0.5) * 2
        dia = smooth(0.48, 0.30, a + b)
        core = smooth(0.2, 0.06, a + b)
        img = mixc(img, cream, dia * 0.9)
        img = mixc(img, teal, core * 0.9)
    # central small crosses / stars
    cu = np.abs(((u * 13.0 + 0.5) % 1.0) - 0.5) * 2
    cvv = np.abs(((v * 5.0) % 1.0) - 0.5) * 2
    star = smooth(0.16, 0.07, np.minimum(cu, cvv)) * smooth(0.85, 0.55, np.maximum(cu, cvv))
    img = mixc(img, ochre, star * 0.9)
    # fray + mottle + painted wear
    img = mixc(img, blur(img, 1.2), 0.45)
    scatter_strokes(img, rng, 200, (0, W), (0, H), (6, 22), (1.5, 4.5), (0.0, 0.5),
                    lambda px, py: img[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] * rng.uniform(0.8, 1.2),
                    alpha=(0.12, 0.3), soft=1.0)
    # soft crumb / stain spots
    for _ in range(7):
        dab(img, rng.uniform(0, W), rng.uniform(0, H), rng.uniform(5, 16), rng.uniform(4, 10),
            rng.uniform(0, 3), hx("3c1218") * rng.uniform(0.8, 1.2), 0.20, 1.4)
    img *= tooth(W, H, rng, 0.055, 1.5)[..., None]
    return clamp01(img * 1.03)


def curtain(rng):
    W, H = 256, 384
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(80, 60, 0.8), (24, 20, 0.5)]))
    img = ramp(t, [(0.0, hx("6a2a1d")), (0.4, hx("8e3c22")), (0.75, hx("ac4e2a")), (1.0, hx("c46331"))])
    cream = hx("e6c592")
    teal = hx("214e4a")
    gold = hx("d9983b")
    # vertical folk stripes with small diamond chain
    stripe = 0.5 + 0.5 * np.cos(u * 2 * PI * 6)
    img = mixc(img, img * hx("b05a2e") * 1.45, smooth(0.55, 0.82, stripe) * 0.5)
    # embroidered columns
    for xc in [0.18, 0.50, 0.82]:
        dx = np.abs(u - xc) * W
        img = mixc(img, gold, smooth(4.5, 2.2, dx) * 0.75)
        chain = np.abs(((v * 9.0) % 1.0) - 0.5) * 2
        img = mixc(img, cream, smooth(0.42, 0.2, chain) * smooth(12.0, 6.5, dx) * 0.8)
        img = mixc(img, teal, smooth(0.16, 0.05, chain) * smooth(5.0, 2.0, dx) * 0.9)
    # horizontal border near the hem
    img = mixc(img, teal, gauss2(W, H, W * 0.5, H * 0.90, W * 0.7, 5.0, x=xx, y=yy) * 0.8)
    img = mixc(img, cream, gauss2(W, H, W * 0.5, H * 0.86, W * 0.7, 2.4, x=xx, y=yy) * 0.8)
    img = mixc(img, blur(img, 1.0), 0.3)
    # painted fold shadows: vertical bands of value across u (tied to curtain folds)
    folds = 0.5 + 0.5 * np.sin(u * 2 * PI * 4.5 + 0.5)
    img *= 0.72 + 0.42 * folds[..., None]
    scatter_strokes(img, rng, 180, (0, W), (0, H), (8, 34), (2, 6), (PI / 2, 0.2),
                    lambda px, py: img[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] * rng.uniform(0.82, 1.2),
                    alpha=(0.12, 0.3), soft=1.0)
    img *= tooth(W, H, rng, 0.045, 1.5)[..., None]
    return clamp01(img * 1.04)


def sky(rng):
    """Snowy night seen through the kitchen window. Stored 256 x 384."""
    W, H = 256, 384
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    t = clamp01(v)
    img = ramp(t, [(0.0, hx("0b1230")), (0.25, hx("111d44")), (0.48, hx("1c3060")),
                   (0.62, hx("314f7e")), (1.0, hx("3d5e88"))])
    # blue banding / clouds
    cl = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(70, 90, 0.8), (28, 40, 0.5)]))
    img = mixc(img, hx("4a6c9b"), smooth(0.55, 0.95, cl) * 0.35 * (1 - smooth(0.75, 0.45, v)))
    # moon: pale disc + halo, upper left of the window
    mx, my = W * 0.26, H * 0.20
    halo = gauss2(W, H, mx, my, 56, 56, x=xx, y=yy)
    img += halo[..., None] * np.array([0.24, 0.28, 0.28])
    disc = smooth(1.0, 0.88, np.sqrt(((xx - mx) / 27) ** 2 + ((yy - my) / 27) ** 2))
    img = mixc(img, hx("e9e3c8") + 0.1 * (halo[..., None]), disc * 0.95)
    moon_tex = fbm(W, H, rng, [(9, 9, 0.8), (4, 4, 0.4)])
    img *= 1 - 0.10 * disc[..., None] * moon_tex[..., None]
    # stars / sparse snow
    for _ in range(70):
        px, py = rng.uniform(0, W), rng.uniform(0, H * 0.58)
        dab(img, px, py, rng.uniform(0.7, 1.7), rng.uniform(0.7, 1.7), 0, hx("dfe8ff"),
            rng.uniform(0.35, 0.9), 0.7)
    # distant snowy hills
    hill1 = H * (0.47 + 0.03 * np.sin(u * 5.2 + 0.8) + 0.02 * np.sin(u * 11.3))
    img = mixc(img, hx("45618c"), smooth(2.0, -3.0, yy - hill1) * 0.86)
    img = mixc(img, hx("6e8db4"), smooth(2.5, -3.0, yy - hill1 - 14) * 0.72)
    # pine forest: three ranks of silhouette trees, nearer = darker/taller
    for rank, (base_y, hmin, hmax, colr, snowc, n) in enumerate([
        (0.455, 0.20, 0.30, hx("1a3450"), hx("8aa6cc"), 20),
        (0.545, 0.24, 0.36, hx("10253c"), hx("7a98c0"), 14),
        (0.66, 0.14, 0.24, hx("0a1a2b"), hx("6886ae"), 8),
    ]):
        for i in range(n):
            tx = rng.uniform(-8, W + 8)
            th = H * rng.uniform(hmin, hmax)
            tw = th * rng.uniform(0.20, 0.30)
            top = H * base_y - th
            # triangular tree with stepped branch tiers
            for k in range(5):
                yy0 = top + th * (k / 5.0) ** 0.9
                ww = tw * (0.15 + 0.85 * (k + 1) / 5.0)
                for sx in [-1, 1]:
                    px = tx + sx * ww * 0.45
                    dab(img, tx + sx * ww * 0.25, yy0 + th * 0.075, ww * 0.55, th * 0.085,
                        sx * 0.45, colr * rng.uniform(0.86, 1.1), 0.95, 0.85, 0.3, rng)
                # snow caught on the upper side of each tier
                dab(img, tx - ww * 0.18, yy0 + th * 0.035, ww * 0.34, th * 0.030, -0.35,
                    snowc * rng.uniform(0.8, 1.1), 0.72, 0.9, 0.2, rng)
            dab(img, tx, top + th * 0.52, tw * 0.09, th * 0.48, 0, colr * 0.78, 0.9, 0.9)
    # snowy ground with drift shadows
    ground_y = H * 0.76
    gmask = smooth(3.0, -3.0, yy - (ground_y + 4 * np.sin(u * 4.0)))
    gcol = ramp(clamp01(0.5 + 0.5 * fbm(W, H, rng, [(40, 70, 0.8), (14, 26, 0.5)])), [
        (0.0, hx("3c5880")), (0.5, hx("6e8eb6")), (1.0, hx("a4c0dd")),
    ])
    img = mixc(img, gcol, gmask * 0.92)
    # tiny far cabin with a lit window
    cx, cy = W * 0.70, H * 0.655
    dab(img, cx, cy, 17, 11, 0, hx("17202c"), 0.95, 0.85)
    dab(img, cx, cy - 10, 19, 7, 0, hx("b8cbe2"), 0.9, 0.85)
    dab(img, cx + 4, cy + 2, 4.0, 4.5, 0, hx("ffb653"), 0.95, 0.9)
    dab(img, cx + 4, cy + 2, 12, 12, 0, hx("ff9a3d"), 0.30, 1.6)
    # extra painted snowflakes in front of the forest
    for _ in range(150):
        px, py = rng.uniform(0, W), rng.uniform(0, H * 0.95)
        r = rng.uniform(0.9, 2.7)
        dab(img, px, py, r, r, 0, hx("eef4ff"), rng.uniform(0.5, 0.95), 0.8)
    img = blur(img, 0.3)
    return clamp01(img * 1.12)


def iron(rng):
    W = H = 256
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(70, 70, 0.8), (22, 26, 0.55), (8, 9, 0.3)]))
    img = ramp(t, [(0.0, hx("15181c")), (0.35, hx("23272c")), (0.62, hx("363a3c")),
                   (0.82, hx("4b4a45")), (1.0, hx("6a6254"))])
    # rust bloom
    rust = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(44, 44, 0.8), (14, 16, 0.5)]))
    img = mixc(img, hx("6e3a1f") * rng.uniform(0.9, 1.1), smooth(0.62, 0.95, rust) * 0.55)
    scatter_strokes(img, rng, 260, (0, W), (0, H), (8, 40), (2.0, 7.0), (0.6, 0.9),
                    lambda px, py: img[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] * rng.uniform(0.72, 1.3),
                    alpha=(0.14, 0.36), soft=1.0, bristle=0.25)
    img *= tooth(W, H, rng, 0.06, 1.8)[..., None]
    return clamp01(img)


def copper(rng):
    W = H = 128
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(30, 30, 0.8), (10, 12, 0.5)]))
    img = ramp(t, [(0.0, hx("6d3113")), (0.35, hx("a04e1c")), (0.65, hx("c76c28")),
                   (0.85, hx("e08f3c")), (1.0, hx("f2b25c"))])
    img = mixc(img, hx("3d6a58"), smooth(0.72, 0.98, clamp01(0.5 + 0.5 * fbm(W, H, rng, [(24, 24, 0.8)]))) * 0.35)
    scatter_strokes(img, rng, 120, (0, W), (0, H), (8, 30), (2, 6), (0.3, 0.8),
                    lambda px, py: img[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] * rng.uniform(0.8, 1.25),
                    alpha=(0.16, 0.35), soft=1.0)
    return clamp01(blur(img, 0.4) * 1.04)


def ceramic(rng):
    """Cream salt-glazed stoneware with a cobalt / ochre folk band."""
    W = H = 128
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(40, 40, 0.8), (12, 14, 0.5)]))
    img = ramp(t, [(0.0, hx("b89868")), (0.4, hx("d5bb8c")), (0.75, hx("ecd7ab")), (1.0, hx("f6e6c0"))])
    blue = hx("274a6a")
    ochre = hx("c98a3a")
    # painted bands around v = 0.2 and 0.8 and dashes in between
    for yc, ww in [(0.16, 2.8), (0.24, 1.6), (0.78, 1.6), (0.86, 2.8)]:
        band = gauss2(W, H, W * 0.5, H * yc, W * 0.7, ww, x=xx, y=yy)
        img = mixc(img, blue, clamp01(band * 1.4) * 0.82)
    dots = np.abs(((xx / 16.0) % 1.0) - 0.5) * 2
    dv = np.abs((yy / H - 0.51) * 2.6)
    img = mixc(img, ochre, smooth(0.45, 0.22, dots + dv) * 0.8)
    scatter_strokes(img, rng, 70, (0, W), (0, H), (6, 20), (1.5, 4), (1.2, 0.5),
                    lambda px, py: img[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] * rng.uniform(0.84, 1.16),
                    alpha=(0.12, 0.28), soft=1.0)
    return clamp01(blur(img, 0.45) * 1.03)


def mug(rng):
    """Hand-thrown stoneware mug wrap. u wraps the cylinder, v top->bottom."""
    W, H = 256, 128
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    # upper cream slip glaze drip, lower iron-rich clay
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(30, 60, 0.8), (10, 22, 0.5)]))
    clay = ramp(t, [(0.0, hx("6e4326")), (0.45, hx("93603a")), (0.8, hx("b27c4c")), (1.0, hx("c6925c"))])
    cream = ramp(t, [(0.0, hx("bfa377")), (0.45, hx("e2c99b")), (0.8, hx("f2ddb2")), (1.0, hx("faecc8"))])
    drip = 0.46 + 0.035 * np.sin(u * 2 * PI * 5 + 0.7) + 0.028 * np.sin(u * 2 * PI * 11 + 2.1)
    top = smooth(drip + 0.02, drip - 0.02, v)
    img = mixc(clay, cream, top)
    # decorative band: teal double line + repeated leaf / wave motif
    teal = hx("1f4f52")
    rust = hx("a5421f")
    for yc, ww in [(0.13, 2.4), (0.20, 1.3), (0.36, 1.8)]:
        img = mixc(img, teal, clamp01(gauss2(W, H, W * 0.5, H * yc, W * 0.7, ww, x=xx, y=yy) * 1.5) * 0.86)
    wave = np.abs(((u * 10.0) % 1.0) - 0.5) * 2
    leaf = smooth(0.10, 0.02, wave) * gauss2(W, H, W * 0.5, H * 0.28, W * 0.7, H * 0.035, x=xx, y=yy)
    img = mixc(img, rust, clamp01(leaf * 2.2) * 0.85)
    # clay speckles and throw rings
    rings = 0.5 + 0.5 * np.sin(v * 2 * PI * 17 + u * 2 * PI * 2)
    img *= 0.93 + 0.10 * rings[..., None]
    scatter_strokes(img, rng, 90, (0, W), (0, H), (6, 26), (1.2, 3.2), (0.0, 0.25),
                    lambda px, py: img[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] * rng.uniform(0.85, 1.17),
                    alpha=(0.12, 0.28), soft=1.0)
    return clamp01(blur(img, 0.35) * 1.04)


def bread(rng):
    W = H = 128
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(36, 36, 0.85), (12, 12, 0.55), (4, 4, 0.3)]))
    img = ramp(t, [(0.0, hx("5e3212")), (0.32, hx("96541c")), (0.58, hx("c07a2e")),
                   (0.80, hx("dfa253")), (1.0, hx("f1cd8a"))])
    # flour dusting in the scored ridges
    score = np.abs(((xx / W * 2.6) % 1.0) - 0.5) * 2
    dust = smooth(0.62, 0.9, score) * smooth(0.28, 0.6, t)
    img = mixc(img, hx("f3e2bd"), dust * 0.68)
    # darker roasted patches
    patch = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(24, 24, 0.85), (8, 8, 0.5)]))
    img = mixc(img, hx("7c3e14"), smooth(0.60, 0.92, patch) * 0.42)
    scatter_strokes(img, rng, 170, (0, W), (0, H), (5, 18), (1.5, 4.5), (0.8, 0.8),
                    lambda px, py: img[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] * rng.uniform(0.72, 1.28),
                    alpha=(0.18, 0.40), soft=1.0)
    img *= tooth(W, H, rng, 0.04, 1.6)[..., None]
    return clamp01(img * 1.02)


def orange(rng):
    W = H = 96
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(24, 24, 0.8), (7, 7, 0.6)]))
    img = ramp(t, [(0.0, hx("a84510")), (0.4, hx("d26516")), (0.72, hx("ec8620")), (1.0, hx("f8ab3c"))])
    pips = rng.standard_normal((H, W)).astype(np.float32) * 0.05
    img *= (1 + pips)[..., None]
    return clamp01(img * 1.04)


def hair(rng):
    W = H = 256
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(40, 30, 0.9), (14, 10, 0.55)]))
    img = ramp(t, [(0.0, hx("140d09")), (0.35, hx("271810")), (0.62, hx("402618")),
                   (0.82, hx("5c361c")), (1.0, hx("7c4a24"))])
    # directional wavy strokes: broad chunky locks
    for i in range(260):
        px, py = rng.uniform(0, W), rng.uniform(0, H)
        ln, wd = rng.uniform(22, 80), rng.uniform(3.0, 11.0)
        ang = np.pi / 2 + 0.35 * np.sin(px * 0.03 + py * 0.012) + rng.normal(0, 0.12)
        k = rng.choice([0.55, 0.7, 0.9, 1.12, 1.3, 1.45])
        c = img[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] * k * np.array(
            [1.0, rng.uniform(0.9, 1.03), rng.uniform(0.78, 0.95)])
        dab(img, px, py, ln * 0.5, wd * 0.5, ang, c, rng.uniform(0.28, 0.62), 1.0, 0.55, rng)
    img *= tooth(W, H, rng, 0.05, 1.6)[..., None]
    return clamp01(blur(img, 0.35) * 1.03)


def skin(rng):
    """Mottled hand/neck skin: warm ochre with red and cool blotches."""
    W = H = 128
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(36, 36, 0.85), (12, 12, 0.55), (4, 4, 0.25)]))
    img = ramp(t, [(0.0, hx("8f553c")), (0.3, hx("b87554")), (0.55, hx("d08e62")),
                   (0.78, hx("e2a47c")), (1.0, hx("efb992"))])
    red = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(28, 28, 0.8), (9, 9, 0.5)]))
    img = mixc(img, hx("c26846"), smooth(0.62, 0.95, red) * 0.24)
    cool = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(22, 22, 0.8)]))
    img = mixc(img, hx("7e5a55"), smooth(0.70, 0.98, cool) * 0.20)
    scatter_strokes(img, rng, 110, (0, W), (0, H), (4, 16), (1.2, 3.6),
                    (rng.uniform(0, 3), 1.0),
                    lambda px, py: img[int(np.clip(py, 0, H - 1)), int(np.clip(px, 0, W - 1))] * rng.uniform(0.82, 1.2),
                    alpha=(0.12, 0.30), soft=1.0)
    img *= tooth(W, H, rng, 0.03, 1.8)[..., None]
    return clamp01(img * 1.02)


def fire(rng):
    """Emissive fire mouth: coals, flame tongues painted as dabs. 192 x 128."""
    W, H = 192, 128
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    img = np.zeros((H, W, 3), np.float32) + hx("3a0f05")
    # dark coals / log silhouettes
    for _ in range(12):
        dab(img, rng.uniform(10, W - 10), rng.uniform(H * 0.62, H * 0.92), rng.uniform(12, 28),
            rng.uniform(5, 11), rng.normal(0, 0.5), hx("1c0a06") * rng.uniform(0.7, 1.2), 0.9, 0.85)
    # flame body: hot core near bottom centre, orange tongues
    heat = gauss2(W, H, W * 0.50, H * 0.78, W * 0.36, H * 0.38, x=xx, y=yy)
    heat += 0.7 * gauss2(W, H, W * 0.42, H * 0.66, W * 0.16, H * 0.28, x=xx, y=yy)
    heat += 0.55 * gauss2(W, H, W * 0.60, H * 0.60, W * 0.13, H * 0.26, x=xx, y=yy)
    f = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(28, 22, 0.8), (11, 9, 0.5)]))
    heat = clamp01(heat * (0.65 + 0.5 * f) * 1.25)
    firec = ramp(heat, [(0.0, hx("3c0d04")), (0.22, hx("a52c08")), (0.48, hx("ef6a12")),
                        (0.72, hx("ffa72e")), (0.9, hx("ffdc78")), (1.0, hx("fff2c0"))])
    img = np.maximum(img, firec)
    # lingering dark iron bars over the mouth
    for gx in [0.28, 0.5, 0.72]:
        img = mixc(img, hx("1a0d0a"), gauss2(W, H, W * gx, H * 0.5, 5, H * 0.7, x=xx, y=yy) * 0.85)
    img = mixc(img, hx("140a08"), gauss2(W, H, W * 0.5, H * 0.06, W * 0.7, 14, x=xx, y=yy) * 0.75)
    return clamp01(img * 1.08)


def steam(rng):
    """Soft additive puff sprite (grayscale, multiplied by colour in the shader). 128 x 256."""
    W, H = 128, 256
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = (xx / W - 0.5) * 2, yy / H
    # curling ribbon of puffs rising and widening
    yy2 = 1 - v
    cx = 0.28 * np.sin(yy2 * 3.6 + 0.4) * (0.25 + yy2) + 0.12 * np.sin(yy2 * 8.0)
    wid = 0.15 + 0.55 * yy2
    core = np.exp(-((u - cx) / wid) ** 2 * 2.2)
    env = smooth(0.0, 0.18, yy2) * (1 - smooth(0.72, 1.0, yy2))
    noise = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(36, 26, 0.8), (14, 10, 0.5)]))
    a = clamp01(core * env * (0.55 + 0.65 * noise) * 1.15)
    a = blur(a, 2.2)
    return np.stack([a, a, a], 2)


def snowdot(rng):
    W = 32
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
    r = np.sqrt((xx - 15.5) ** 2 + (yy - 15.5) ** 2) / 12.0
    a = np.clip(1 - r, 0, 1) ** 1.6
    return np.stack([a, a, a], 2)


def make():
    rng = np.random.default_rng(1512)
    return {
        "wall": wall(rng),
        "wood": wood_table(rng),
        "wood_dark": wood_dark(rng),
        "knit": knit(rng),
        "knit_teal": knit_teal(rng),
        "runner": runner(rng),
        "curtain": curtain(rng),
        "sky": sky(rng),
        "iron": iron(rng),
        "copper": copper(rng),
        "ceramic": ceramic(rng),
        "mug": mug(rng),
        "bread": bread(rng),
        "orange": orange(rng),
        "hair": hair(rng),
        "skin": skin(rng),
        "fire": fire(rng),
        "steam": steam(rng),
        "snowdot": snowdot(rng),
        "flat": np.ones((2, 2, 3), np.float32),
        "grain": np.ones((4, 4, 3), np.float32),
        "iris": iris(rng),
        "leaf": leaf(rng),
        "jam": jam(rng),
        "lampglass": lampglass(rng),
        "flame": flame(rng),
        "chili": chili(rng),
    }


def iris(rng):
    W = 64
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32)
    r = np.sqrt((xx - 31.5) ** 2 + (yy - 31.5) ** 2) / 30.0
    ang = np.arctan2(yy - 31.5, xx - 31.5)
    rays = 0.5 + 0.5 * np.sin(ang * 22 + np.sin(ang * 5) * 2)
    img = ramp(clamp01(1 - r), [(0.0, hx("1e110c")), (0.45, hx("6a3a1a")), (0.7, hx("8a5126")),
                                (0.88, hx("5a3016")), (1.0, hx("2a160e"))])
    img *= (0.86 + 0.30 * rays)[..., None]
    return clamp01(img)


def leaf(rng):
    W = H = 64
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(18, 18, 0.8), (6, 6, 0.5)]))
    img = ramp(t, [(0.0, hx("2c4a26")), (0.45, hx("4a7334")), (0.8, hx("6f9a45")), (1.0, hx("92b85c"))])
    mid = gauss2(W, H, W * 0.45, H * 0.5, 2.0, H * 0.6, ang=0.1, x=xx, y=yy)
    img = mixc(img, hx("a8c46a"), clamp01(mid * 1.5) * 0.45)
    return clamp01(img)


def jam(rng):
    W = H = 128
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(30, 40, 0.8), (10, 14, 0.5)]))
    img = ramp(t, [(0.0, hx("3a0c12")), (0.45, hx("6b1218")), (0.8, hx("94201f")), (1.0, hx("bb3a2c"))])
    # glass glints
    gl = smooth(0.10, 0.0, np.abs(xx - W * 0.30)) * smooth(0.2, 0.6, np.sin(yy * 0.09 + 0.5) * 0.5 + 0.5)
    img = mixc(img, hx("ffd9c0"), gl * 0.35)
    return clamp01(blur(img, 0.4) * 1.03)


def lampglass(rng):
    W, H = 48, 96
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    core = np.exp(-((u - 0.5) / 0.42) ** 2 * 2.0)
    vert = smooth(0.0, 0.20, v) * (1 - smooth(0.72, 1.0, v))
    img = ramp(clamp01(0.62 * core * (0.40 + 0.60 * vert) + 0.42 * vert), [
        (0.0, hx("c07a32")), (0.35, hx("f2bf62")), (0.62, hx("ffe096")), (0.85, hx("ffefbc")), (1.0, hx("fff9e0")),
    ])
    # glass edge and rims: amber band where the chimney curves away
    edge = smooth(0.88, 1.0, np.abs(u - 0.5) * 2)
    img = mixc(img, hx("b46a28"), edge * 0.5)
    rim = clamp01(smooth(0.84, 1.0, v) + smooth(0.12, 0.0, v))
    img = mixc(img, hx("a85c22"), rim * 0.55)
    return clamp01(img)


def flame(rng):
    W = H = 48
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = (xx / W - 0.5) * 2, yy / H
    core = np.exp(-(u / (0.35 + 0.35 * v)) ** 2 * 1.8) * smooth(0.0, 0.25, v) * (1 - smooth(0.55, 1.0, v))
    img = ramp(clamp01(core * 1.35), [(0.0, hx("e86a14")), (0.4, hx("ffa62e")), (0.7, hx("ffe07a")),
                                      (1.0, hx("fffbe6"))])
    return clamp01(img)


def chili(rng):
    W = H = 64
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = clamp01(0.5 + 0.5 * fbm(W, H, rng, [(18, 14, 0.8), (6, 5, 0.5)]))
    img = ramp(t, [(0.0, hx("6e140e")), (0.4, hx("a8261a")), (0.75, hx("d13c22")), (1.0, hx("ed5e32"))])
    hl = gauss2(W, H, W * 0.38, H * 0.5, 3.5, H * 0.42, x=xx, y=yy)
    img = mixc(img, hx("ffb27a"), hl * 0.42)
    return clamp01(blur(img, 0.35) * 1.03)
