"""Painted head map for the character.

The head mesh is the MakeHuman CC0 base used by earlier tests. Its rest
positions are rasterised into the UV layout so that form shading, brows,
eyes, nose, lips and beard can be painted directly at final-map resolution,
then roughened with visible brush dabs.
"""
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

import paintlib as P
from model import data
from paintlib import blur, clamp01, dab, fbm, gauss2, hx, mixc, ramp, scatter_strokes, smooth, tooth

cv.setNumThreads(1)
S = 512


def head_coords(size=S):
    d = np.load(data / "renzo.npz")
    p, f, uv = d["base"], d["faces"], d["uv"]
    f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    uv = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])
    xyz = np.zeros((size, size, 3), np.float32)
    mask = np.zeros((size, size), np.float32)
    for fi in range(len(f)):
        tri = f[fi]
        q = p[tri] * 1000.0
        t = uv[fi] * size
        x0, y0 = np.floor(t.min(0)).astype(int)
        x1, y1 = np.ceil(t.max(0)).astype(int)
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(size - 1, x1), min(size - 1, y1)
        if x1 < x0 or y1 < y0:
            continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1].astype(np.float32)
        a, b, c = t[0], t[1], t[2]
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-7:
            continue
        w0 = ((b[1] - c[1]) * (xx + 0.5 - c[0]) + (c[0] - b[0]) * (yy + 0.5 - c[1])) / den
        w1 = ((c[1] - a[1]) * (xx + 0.5 - c[0]) + (a[0] - c[0]) * (yy + 0.5 - c[1])) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        if not inside.any():
            continue
        vals = w0[..., None] * q[0] + w1[..., None] * q[1] + w2[..., None] * q[2]
        sub = xyz[y0:y1 + 1, x0:x1 + 1]
        sm = mask[y0:y1 + 1, x0:x1 + 1]
        sub[inside] = vals[inside]
        sm[inside] = 1.0
    # extend coordinates outward so blur/mips never hit black
    m = (mask > 0).astype(np.float32)
    for _ in range(10):
        b = cv.blur(xyz * m[..., None], (5, 5)) / np.maximum(1e-5, cv.blur(m, (5, 5)))[..., None]
        grow = (m == 0) & (cv.blur(m, (5, 5)) > 0.02)
        xyz[grow] = b[grow]
        m = np.maximum(m, grow.astype(np.float32))
    return xyz, mask


def _arch(x):
    """Brow centre line y (mm) for |x| mm."""
    return 15.5 + 6.6 * np.sin((x - 8.0) * 0.078) - 0.0024 * (x - 25.0) ** 2


def headmap(rng):
    xyz, mask = head_coords(S)
    X, Y, Z = xyz[..., 0], xyz[..., 1], xyz[..., 2]
    ax = np.abs(X)
    y, z = Y, Z
    front = smooth(10.0, 40.0, z)

    base_src = np.asarray(Image.open(data / "skin.png").convert("RGB"), np.float32) / 255.0
    base_src = cv.resize(base_src, (S, S), interpolation=cv.INTER_AREA)
    # recolour the MakeHuman photo skin toward Bram's ruddy palette
    skin = (base_src - [0.80, 0.63, 0.53]) * 1.25 + [0.81, 0.61, 0.49]
    skin = np.clip(skin, 0.08, 1.15)
    img = skin.copy()

    # -- broad colour fields (rest space) -------------------------------------
    t = clamp01(0.5 + 0.5 * fbm(S, S, rng, [(90, 90, 0.9), (30, 30, 0.55), (10, 10, 0.25)]))
    warm = ramp(t, [(0.0, hx("9c6046")), (0.4, hx("c2835f")), (0.7, hx("d99c74")), (1.0, hx("eab88e"))])
    m = smooth(0.25, 0.6, mask) * smooth(5.0, 25.0, z)
    img = mixc(img, warm, 0.55 * m)
    # forehead lit from the table lamp (high, slightly screen-left)
    fore = gauss2(S, S, 0, 48, 36, 22, x=ax, y=y) * front
    img += fore[..., None] * np.array([0.16, 0.11, 0.055])
    # temples & sides in shadow
    side = smooth(38.0, 76.0, ax) * front
    img = mixc(img, img * np.array([0.76, 0.68, 0.66]) + np.array([0.015, 0.0, 0.01]), side * 0.55)
    # cheeks: ruddier, warm orange-red
    cheek = gauss2(S, S, 46, -30, 22, 17, x=ax, y=y) * front
    img = mixc(img, hx("d27d5e"), cheek * 0.36)
    # nose: redder tip, dark sides, bright ridge
    nose = gauss2(S, S, 0, -39, 13, 13, x=ax, y=y) * front
    img = mixc(img, hx("c9755a"), nose * 0.30)
    ridge = gauss2(S, S, 0, -8, 4.6, 24, x=ax, y=y) * front
    img += ridge[..., None] * np.array([0.16, 0.115, 0.07])
    sidebar = gauss2(S, S, 11.5, -28, 4.2, 22, x=ax, y=y) * front
    img = mixc(img, hx("7e4426"), sidebar * 0.38)
    tip = gauss2(S, S, -2.5, -37, 5.5, 4.8, x=ax, y=y) * front
    img += tip[..., None] * np.array([0.20, 0.145, 0.085])
    under = gauss2(S, S, 0, -53, 15, 4.5, x=ax, y=y) * front
    img = mixc(img, hx("6d3a22"), under * 0.62)
    for sx in (-1, 1):
        nostril = gauss2(S, S, sx * 6.5, -49, 4.2, 2.6, x=X, y=y) * front
        img = mixc(img, hx("3a1c12"), nostril * 0.88)

    # -- eye sockets, bags, lids ----------------------------------------------
    for sx in (-1, 1):
        ex = sx * 29.4
        sock = gauss2(S, S, ex, 2.5, 17, 9.5, x=X, y=y) * front
        img = mixc(img, hx("7a4027"), sock * 0.50)
        bag = gauss2(S, S, ex, -9.5, 13, 3.4, x=X, y=y) * front
        img = mixc(img, hx("8c4a2c"), bag * 0.45)
        fold = gauss2(S, S, ex + sx * 0.8, -15.5, 12, 2.0, x=X, y=y) * front
        img = mixc(img, hx("a0552f"), fold * 0.34)
        lidline = gauss2(S, S, ex, 5.2, 13.5, 1.9, x=X, y=y) * front
        img = mixc(img, hx("4a2417"), lidline * 0.62)
        lowline = gauss2(S, S, ex, -5.8, 12.5, 1.4, x=X, y=y) * front
        img = mixc(img, hx("5c2e1c"), lowline * 0.48)
        # crow's feet
        for k in range(3):
            line = gauss2(S, S, sx * (47 + k * 1.5), 1 - k * 5, 9, 0.95, ang=sx * (0.15 + 0.14 * k), x=X, y=y) * front
            img = mixc(img, hx("94502f"), line * 0.36)

    # -- smile / nasolabial lines (rest space) --------------------------------
    for sx in (-1, 1):
        # curve from nose wing down around the mouth corner
        cx = sx * (15.5 + 7.5 * clamp01((-(y + 48)) / 30.0))
        nl = gauss2(S, S, cx, -63, 3.0, 16, ang=-sx * 0.32, x=X, y=y) * front
        img = mixc(img, hx("94502e"), nl * 0.34)

    # -- lips, then beard & moustache painted over the lower face -------------
    # mouth: slightly smiling curve
    my = -75.2 + 3.8 * smooth(8.0, 23.0, ax) + 1.0 * smooth(5.0, 0.0, ax)
    mouth_open = gauss2(S, S, 0, my, 18, 2.0, x=X, y=y) * front
    img = mixc(img, hx("3a170f"), mouth_open * 0.88)
    up = gauss2(S, S, 0, my + 3.8 - 1.0 * smooth(6, 15, ax), 16, 3.1, x=X, y=y) * front
    img = mixc(img, hx("b0523a"), up * 0.72)
    low = gauss2(S, S, 0, my - 4.6 + 1.2 * smooth(7, 14, ax), 14, 4.0, x=X, y=y) * front
    img = mixc(img, hx("bb5e42"), low * 0.78)
    lowlight = gauss2(S, S, -2, my - 5.2, 7, 1.7, x=X, y=y) * front
    img += lowlight[..., None] * np.array([0.13, 0.085, 0.052])
    # little shadow dimples at the smile corners
    for sx in (-1, 1):
        corn = gauss2(S, S, sx * 22.5, -70.5, 3.2, 2.6, x=X, y=y) * front
        img = mixc(img, hx("5e2c1c"), corn * 0.45)

    # moustache: two bushy strokes sweeping out and slightly down
    for sx in (-1, 1):
        mu = gauss2(S, S, sx * 15.5, -60.5, 16, 4.4, ang=sx * 0.20, x=X, y=y) * front
        # shape it: present from x=1 to 32 mm, above the lip line
        mu_shape = smooth(1.0, 5.0, ax) * (1 - smooth(25.0, 34.0, ax)) * \
            smooth(-67.5, -63.5, y) * (1 - smooth(-57.0, -52.5, y))
        img = mixc(img, hx("2c1a11"), mu * mu_shape * 0.94)

    # full beard: cheek line sweeps from mouth corner up to sideburn
    beard_line = -56.0 + 0.92 * np.clip(ax - 22.0, 0, 60) ** 1.06      # y of upper beard edge
    beard = smooth(beard_line + 3.0, beard_line - 5.0, y) * smooth(-128.0, -112.0, y) * front
    # keep the lips clear
    lipclear = gauss2(S, S, 0, my - 0.5, 20.5, 7.2, x=X, y=y)
    beard *= 1 - 0.96 * smooth(0.35, 0.62, lipclear)
    # sideburns connect to the hairline
    sideburn = smooth(52.0, 66.0, ax) * smooth(-30.0, -2.0, y) * (1 - smooth(18.0, 34.0, y)) * \
        smooth(8.0, 30.0, z) * smooth(96.0, 74.0, y)
    beard = np.maximum(beard, sideburn * 0.92)
    # neck stubble / shadow below the jaw
    neck = smooth(-112.0, -132.0, y) * smooth(4.0, 30.0, z)
    beard = np.maximum(beard, neck * 0.70)
    img = mixc(img, hx("2b1a12"), beard * 0.93)
    # lighter chestnut / grey strokes painted over the beard
    beard_strength = clamp01(beard)
    scatter_strokes(img, rng, 1300, (0, S), (0, S), (4, 16), (1.2, 3.2), (1.15, 0.9),
                    lambda px, py: rng.choice([hx("6a4426"), hx("7c5231"), hx("9c8a78"), hx("24140e")]) *
                    rng.uniform(0.85, 1.15),
                    alpha=(0.25, 0.6), soft=1.0, weight=lambda px, py: beard_strength[int(py), int(px)])

    # -- eyebrows: thick, dark, a little wild --------------------------------
    for sx in (-1, 1):
        arch = _arch(ax)
        brow = gauss2(S, S, 0, arch, 27, 5.3, x=ax, y=y) * front
        brow *= smooth(5.0, 10.0, ax) * (1 - smooth(46.0, 57.0, ax))
        # thicker inner half
        brow *= 0.78 + 0.46 * smooth(48.0, 20.0, ax)
        img = mixc(img, hx("28160f"), clamp01(brow * 1.25) * 0.97)
        scatter_strokes(img, rng, 70 + 20, (0, S), (0, S), (4, 12), (1.0, 2.6), (0.35 * sx + 0.1, 0.55),
                        lambda px, py: rng.choice([hx("3c2415"), hx("523418"), hx("1a0e0a")]),
                        alpha=(0.3, 0.65), soft=1.0,
                        weight=lambda px, py: clamp01(brow[int(py), int(px)] * 1.2))

    # hairline shadow on the upper forehead
    hairline = smooth(62.0, 84.0, y) * smooth(0.0, 45.0, z) * front
    img = mixc(img, hx("4a2a18"), hairline * 0.40)

    # ears: warm, inner shaded
    ear = smooth(68.0, 82.0, ax) * smooth(-30.0, -5.0, y) * (1 - smooth(35.0, 52.0, y))
    img = mixc(img, hx("c97347"), ear * 0.45)
    earin = gauss2(S, S, 88, 8, 8, 16, x=ax, y=y)
    img = mixc(img, hx("7e4026"), earin * 0.5)

    # -- painterly pass: visible brush dabs & speckle over the face ----------
    face_w = clamp01(smooth(20.0, 55.0, z) * smooth(100.0, 60.0, np.abs(y + 10))) * clamp01(mask)
    scatter_strokes(img, rng, 650, (0, S), (0, S), (5, 20), (2.5, 7.5), (rng.uniform(0, 3), 1.2),
                    lambda px, py: img[int(py) % S, int(px) % S] * rng.uniform(0.82, 1.2) *
                    rng.choice([1.0, 1.0, 1.0, 1.06, 0.94]),
                    alpha=(0.10, 0.30), soft=1.0, bristle=0.2,
                    weight=lambda px, py: face_w[int(py), int(px)])
    # freckles / sun spots
    for _ in range(50):
        px, py = rng.uniform(0, S), rng.uniform(0, S)
        if face_w[int(py), int(px)] > 0.4 and rng.uniform() < 0.7:
            dab(img, px, py, rng.uniform(0.8, 2.0), rng.uniform(0.8, 2.0), 0,
                hx("9a6040") * rng.uniform(0.85, 1.1), rng.uniform(0.12, 0.28), 0.9)
    # paint the far outside of the mask with a plain warm skin so seams vanish
    fill = np.ones_like(img) * hx("b96f43")
    img = mixc(fill, img, smooth(0.02, 0.35, mask))
    img = blur(img, 0.45)
    img *= tooth(S, S, rng, 0.018, 2.0)[..., None]
    return clamp01(img * 1.09)


def make():
    rng = np.random.default_rng(3031)
    return {"head": headmap(rng)}
