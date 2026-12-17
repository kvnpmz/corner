"""Hand-painted character face maps, built in 3D rest-pose coordinates over the MakeHuman UV atlas."""
import numpy as np, cv2
from PIL import Image
from paintlib import *
from uvmaps import uvmap, dilate_rgb


def paint_face(base, look, size=1024, block=3, seed=0):
    xyz, nmap, mask = uvmap(base, size)
    k = size / 1024.0
    X = xyz[..., 0]; Y = xyz[..., 1]; Z = xyz[..., 2]
    N = nmap
    skin = np.array(look['skin'], np.float32) / 255.0
    img = np.ones((size, size, 3), np.float32) * skin
    m1 = fbm(size, size, 90 * k, seed + 3, 4)
    m2 = fbm(size, size, 26 * k, seed + 7, 3)
    img *= (1 + 0.08 * m1 + 0.045 * m2)[..., None]
    img = mix(img, img * [1.0, 0.95, 0.91], 0.35)
    mid = look.get('mid', 9.0)
    eye_x = look.get('eye_x', 29.0); eye_y = look.get('eye_y', 815.0)
    face_y = smooth((Y - 640) / 30) * smooth((960 - Y) / 30)
    front = smooth((Z - 35) / 35) * smooth((N[..., 2] + 0.15) / 0.45)
    w = face_y * front
    dx = X - mid
    adx = np.abs(dx)

    def g3(cx, cy, sx, sy, rot=0.0):
        c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
        ux = dx - cx; uy = Y - cy
        a = (ux * c + uy * s) / sx
        b = (-ux * s + uy * c) / sy
        return np.exp(-(a * a + b * b))

    def pathd(pts):
        pts = np.asarray(pts, np.float32)
        d = np.full(X.shape, 1e9, np.float32)
        for i in range(len(pts) - 1):
            a = pts[i]; b = pts[i + 1]
            ab = b - a; L = float(ab @ ab) + 1e-9
            t = np.clip(((dx - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / L, 0, 1)
            d = np.minimum(d, np.hypot(dx - (a[0] + t * ab[0]), Y - (a[1] + t * ab[1])))
        return d

    # ---- complexion zones ----
    img = mix(img, img * [1.10, 1.06, 0.93], 0.55 * g3(0, 874, 56, 24) * w)
    img = mix(img, img * [0.76, 0.70, 0.74], 0.55 * g3(0, 702, 70, 24) * w)       # under-jaw plane
    img = mix(img, img * [0.80, 0.76, 0.82], 0.5 * (g3(-64, 800, 16, 44) + g3(64, 800, 16, 44)) * w)
    for s in (-1, 1):
        img = mix(img, img * [1.16, 0.74, 0.64] + np.array([0.07, 0.0, 0.0]), 0.66 * g3(s * 34, 783, 23, 15, s * -18) * w)
        img = mix(img, img * [1.16, 1.10, 0.98], 0.5 * g3(s * 36, 801, 18, 7, s * -12) * w)
        img = mix(img, img * [0.74, 0.60, 0.58], 0.5 * g3(s * 53, 765, 12, 21, s * 22) * w)
        img = mix(img, img * [0.90, 0.74, 0.66], 0.35 * g3(s * 26, 762, 16, 22, s * -10) * w)
    # ---- eye sockets ----
    for s in (-1, 1):
        ex = mid + s * eye_x; ey = eye_y + (0.6 if s > 0 else 0.0)
        img = mix(img, img * [0.58, 0.45, 0.42], 0.72 * g3(s * eye_x, ey + 2, 26, 14, s * -6) * w)
        img = mix(img, img * [0.46, 0.33, 0.34], 0.62 * g3(s * eye_x, ey + 10, 23, 6, s * -9) * w)
        img = mix(img, img * [0.80, 0.63, 0.58], 0.5 * g3(s * eye_x, ey - 15, 19, 4.5, s * -8) * w)
        img = mix(img, img * [1.16, 1.10, 0.97], 0.5 * g3(s * 30, ey + 26, 22, 6, s * -8) * w)
    # ---- nose ----
    img = mix(img, img * [0.66, 0.53, 0.50], 0.66 * (g3(-13.5, 800, 6.0, 30) + g3(13.5, 800, 6.0, 30)) * w)
    img = mix(img, img * [1.20, 1.12, 0.98] + 0.02, 0.66 * g3(0, 810, 4.6, 26) * w)
    img = mix(img, img * [1.16, 0.80, 0.69], 0.62 * g3(0, 778, 12, 9) * w)
    img = mix(img, img * [1.24, 1.14, 0.98], 0.6 * g3(-1, 783, 4.8, 4.0) * w)
    img = mix(img, img * [0.46, 0.30, 0.30], 0.78 * g3(0, 766, 20, 5.0) * w)
    for s in (-1, 1):
        img = mix(img, img * [0.34, 0.19, 0.20], 0.82 * g3(s * 11.5, 769.5, 4.4, 2.9, s * 20) * w)
        img = mix(img, img * [0.84, 0.70, 0.66], 0.55 * g3(s * 19.5, 774, 4.6, 7.0, s * 18) * w)
        d = pathd([(s * 15, 769), (s * 22, 757), (s * 28, 742)])
        img = mix(img, img * [0.68, 0.50, 0.48], 0.5 * np.exp(-(d / 2.1) ** 2) * w)
    img = mix(img, img * [0.76, 0.61, 0.58], 0.4 * g3(0, 755, 4.6, 7) * w)
    img = mix(img, img * [1.14, 1.07, 0.96], 0.36 * g3(-7, 754, 3.2, 8) * w)
    img = mix(img, img * [0.54, 0.38, 0.37], 0.66 * g3(0, 735.5, 17, 4.4) * w)
    img = mix(img, img * [1.14, 0.92, 0.82], 0.46 * g3(0, 719, 14, 7) * w)
    img = mix(img, img * [0.82, 0.68, 0.66], 0.4 * g3(0, 703, 24, 6) * w)
    for s in (-1, 1):
        img = mix(img, img * [0.58, 0.42, 0.41], 0.56 * g3(s * 27.5, 746, 4.2, 7.2, s * 18) * w)
    # forehead creases
    for yy, al in [(865, 0.26), (853, 0.19)]:
        line = np.exp(-((Y - (yy + 1.8 * np.sin(dx * 0.11 + yy))) / 1.4) ** 2) * smooth((44 - adx) / 14)
        img = mix(img, img * [0.74, 0.62, 0.60], al * line * w)
    # crow's feet
    for s in (-1, 1):
        for ang, yy in [(-16, 5), (0, 0), (16, -6)]:
            ex = mid + s * (eye_x + 21); ey = eye_y + yy
            a = np.radians(ang)
            px = (dx - s * (eye_x + 21)) * np.cos(a) - (Y - ey) * np.sin(a) * s
            py = (dx - s * (eye_x + 21)) * np.sin(a) * s + (Y - ey) * np.cos(a)
            line = np.exp(-((py) / 1.25) ** 2) * smooth(px / 2) * smooth((13 - px) / 5) * (adx > eye_x + 19)
            img = mix(img, img * [0.70, 0.56, 0.54], 0.46 * line * w)
    # ears
    for s in (-1, 1):
        ear = smooth((adx - 74) / 8) * smooth((840 - Y) / 20) * smooth((Y - 700) / 20) * smooth((60 - np.abs(Z - 5)) / 25)
        img = mix(img, img * [0.80, 0.58, 0.55], 0.55 * ear)
        img = mix(img, img * [1.12, 0.95, 0.88], 0.4 * ear * smooth((-N[..., 0] * np.sign(dx) - 0.2) / 0.5))
    # scalp shadow under the hairline
    scalp = smooth((Y - 880) / 14) * smooth((Z - 10) / 30) + smooth((adx - 60) / 12) * smooth((Y - 820) / 30) * smooth((895 - Y) / 30)
    img = mix(img, img * [0.50, 0.41, 0.40], 0.78 * np.clip(scalp, 0, 1) * face_y)
    # ---- stubble ----
    stub = look.get('stubble', 0.0)
    if stub > 0:
        jaw = smooth((753 - Y) / 14) * smooth((Y - 686) / 8) * smooth((76 - adx) / 16) * smooth((Z - 20) / 30)
        jaw *= 1 - smooth(g3(0, 748, 19, 6) * 1.2)
        moust = smooth((757 - Y) / 5) * smooth((Y - 747) / 4) * smooth((27 - adx) / 8) * smooth((Z - 90) / 20) * 0.6
        jaw *= 1 - 0.6 * g3(34, 778, 18, 10) - 0.6 * g3(-34, 778, 18, 10)
        sm = np.clip((jaw + moust) * stub, 0, 1)
        speck = norm01(fbm(size, size, 4.2 * k, seed + 31, 2))
        sm = sm * (0.5 + 0.6 * speck)
        img = mix(img, img * [0.58, 0.52, 0.55] + np.array([0.012, 0.012, 0.024]), np.clip(sm, 0, 0.8))
    # ---- eyelids & lashes (painted rim around the eye opening) ----
    lash = np.array(look.get('lash', [42, 24, 20]), np.float32) / 255.0
    for s in (-1, 1):
        ex = mid + s * eye_x; ey = eye_y + (0.6 if s > 0 else 0.0)
        inner = ex - s * 15.5; outer = ex + s * 17.0
        u = np.clip((dx - inner) / (outer - inner), 0, 1)
        ylid = ey + 4.0 + 9.2 * np.maximum(0, np.sin(np.pi * np.clip(u * 0.94 + 0.03, 0, 1))) ** 0.62 + 1.8 * u * s
        thick = (0.6 + 2.4 * np.maximum(0, np.sin(np.pi * np.clip(u * 0.92 + 0.04, 0, 1))) ** 0.5) * (0.45 + 0.55 * u)
        band = np.exp(-((Y - ylid) / np.maximum(thick, 0.3)) ** 2) * smooth(u / 0.06) * smooth((1 - u) / 0.08) * smooth((Z - 80) / 25)
        img = mix(img, np.broadcast_to(lash, img.shape), 0.94 * band * w)
        # crease above the lash
        ycr = ylid + 5.2 + 1.5 * np.sin(np.pi * u)
        crease = np.exp(-((Y - ycr) / 1.15) ** 2) * smooth(u / 0.1) * smooth((1 - u) / 0.15) * smooth((Z - 80) / 25)
        img = mix(img, img * [0.62, 0.48, 0.46], 0.6 * crease * w)
        # lower lid line
        ylo = ey - 4.2 - 8.2 * np.maximum(0, np.sin(np.pi * np.clip(u * 0.94 + 0.03, 0, 1))) ** 0.75
        lowband = np.exp(-((Y - ylo) / 1.2) ** 2) * smooth(u / 0.08) * smooth((1 - u) / 0.1) * smooth((Z - 80) / 25)
        img = mix(img, img * [0.60, 0.44, 0.42], 0.5 * lowband * w)
    # ---- eyebrows ----
    brow_col = np.array(look.get('brow', [64, 38, 25]), np.float32) / 255.0
    brow_col2 = np.array(look.get('brow2', [128, 82, 48]), np.float32) / 255.0
    bw = look.get('brow_w', 1.0)
    for s in (-1, 1):
        ex0 = mid + s * eye_x
        ey = eye_y + (0.6 if s > 0 else 0.0)
        t = np.clip((adx - 7) / 60.0, 0, 1)
        cy = ey + 27 + 13 * np.sin(np.clip((t - 0.04) / 0.9, 0, 1) ** 0.8 * np.pi) * (0.55 + 0.45 * t) - 4 * t
        thick = bw * (7.2 * (0.35 + 0.65 * np.maximum(0.0, np.sin(np.clip(t * 1.12 + 0.06, 0, 1) * np.pi)) ** 0.55))
        d = np.abs(Y - cy) / np.maximum(thick, 0.4)
        shape = smooth((1.0 - d) / 0.35) * smooth((t + 0.02) / 0.08) * smooth((1.0 - t) / 0.12)
        stri = norm01(fbm(size, size, 7 * k, seed + 41 + s, 2))
        hair_stroke = 0.72 + 0.55 * np.sin((Y - cy) * 1.25 + adx * 0.35 + 3 * stri)
        shape *= np.clip(0.62 + 0.38 * hair_stroke, 0, 1) * smooth((Z - 80) / 25)
        shape *= smooth((1.25 - d) / 0.25)
        img = mix(img, np.broadcast_to(brow_col, img.shape), 0.94 * shape)
        img = mix(img, np.broadcast_to(brow_col2, img.shape), 0.42 * shape * smooth((stri - 0.55) / 0.25) * smooth((d - 0.15) / 0.4) * 0.8)
    # lips underlay & corner dimples
    lip = g3(0, 744, 25, 11, 0)
    img = mix(img, img * [0.82, 0.68, 0.65], 0.55 * lip * w)
    for s in (-1, 1):
        img = mix(img, img * [0.42, 0.27, 0.26], 0.62 * g3(s * 23, 745, 3.0, 3.4) * w)
    # ---- chunky texels & gouache dabs ----
    if block > 1:
        img = chunks(img, block)
    dabs(img, look.get('dabs', 110), seed + 51,
         [skin * [1.14, 0.90, 0.80], skin * [0.88, 0.80, 0.82], skin * [1.06, 1.0, 0.9]],
         radius=(4 * k, 13 * k), elong=(1.2, 2.4), alpha=(0.05, 0.15))
    if block > 1:
        img = chunks(img, max(1, block // 2))
    img = np.clip(img, 0, 1)
    out, m2d = dilate_rgb(img, mask, iters=14)
    return to_img(out)


def paint_eyes(iris_rgb=(128, 82, 44), size=384, sclera=(248, 240, 224)):
    y, x = (np.mgrid[:size, :size] - size / 2 + 0.5) / (size / 2)
    r = np.hypot(x, y); a = np.arctan2(y, x)
    ir = np.array(iris_rgb, np.float32) / 255.0
    sc = np.array(sclera, np.float32) / 255.0
    img = np.ones((size, size, 3), np.float32) * sc
    edge = smooth((r - 0.42) / 0.5)
    img = mix(img, sc * [0.74, 0.66, 0.74], 0.6 * edge)
    ve = norm01(fbm(size, size, 28, 5, 2))
    img = mix(img, sc * [0.92, 0.70, 0.70], 0.28 * smooth((ve - 0.62) / 0.25) * smooth((r - 0.4) / 0.2))
    iris_r = 0.345
    m_iris = smooth((iris_r - r) / 0.022)
    ring = 0.72 + 0.24 * np.sin(19 * a + 0.7 * np.sin(5 * r + 2 * a)) + 0.12 * np.cos(47 * a + 3 * r)
    ring += 0.42 * smooth((r - iris_r * 0.58) / (iris_r * 0.42))
    ring -= 0.48 * smooth((r - iris_r * 0.82) / (iris_r * 0.18))
    col = ir * np.clip(ring, 0.04, 1.6)[..., None]
    col = mix(col, np.clip(ir * [2.1, 1.65, 1.15] + 0.05, 0, 1), 0.42 * smooth((0.27 - r) / 0.1) * smooth((r - 0.17) / 0.05))
    img = mix(img, col, m_iris)
    img = mix(img, [0.03, 0.018, 0.018], smooth((0.182 - r) / 0.02))
    g1 = smooth((0.075 - np.hypot(x + 0.105, y - 0.115)) / 0.018)
    g2 = smooth((0.030 - np.hypot(x - 0.115, y + 0.095)) / 0.012)
    img = mix(img, [1.0, 0.985, 0.94], g1)
    img = mix(img, [1.0, 0.9, 0.84], 0.65 * g2)
    return Image.fromarray(to_img(img))
