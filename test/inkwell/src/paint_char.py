"""Paint the character's albedo maps in UV space.

The skin starts from the CC0 MakeHuman middle-aged skin and gets painted features
(brows, lash line, stubble, lips, warmth, hair cap). The sweater is repainted over the
CC0 casual suit layout. 3D procedural marks use a rasterised rest-pose position map,
so they follow the head rather than the UV islands.
"""
from pathlib import Path

import cv2
import numpy as np

import mh
import noise as N
import uvgl

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
TEX = BUILD / "tex"
S = 2048

SKIN = mh.ASSETS / "skins/middleage_caucasian_male/middleage_lightskinned_male_diffuse.png"
HAIR_DARK = np.array([0.028, 0.017, 0.011])
HAIR_LIGHT = np.array([0.13, 0.078, 0.046])


def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def load_rgb(path, size=None):
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if im.ndim == 2:
        im = np.repeat(im[..., None], 3, -1)
    alpha = None
    if im.shape[2] == 4:
        alpha = im[..., 3].astype(np.float32) / 255
        im = im[..., :3]
    im = im[..., ::-1].astype(np.float32) / 255
    if size and im.shape[0] != size:
        im = cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA)
        if alpha is not None:
            alpha = cv2.resize(alpha, (size, size), interpolation=cv2.INTER_AREA)
    return im, alpha


def save(path, rgb, alpha=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    out = np.clip(rgb, 0, 1)[..., ::-1]
    if alpha is not None:
        out = np.concatenate([out, np.clip(alpha, 0, 1)[..., None]], -1)
    cv2.imwrite(str(path), np.uint8(out * 255 + 0.5))


def body_maps(f):
    fv = uvgl.quads_to_tris(f["fv"])
    ft = uvgl.quads_to_tris(f["ft"])
    uv = f["vt"][ft]
    vals = np.stack([f["hair"], f["beard"], f["lip"], f["hair_h"]], -1)[fv]
    fields = uvgl.raster(uv, vals, S)
    pos = uvgl.raster(uv, f["pos"][fv], S)
    cov = pos[..., 3]
    return fields, pos[..., :3], cov


def paint_skin():
    f = np.load(BUILD / "char/fields.npz")
    fields, pos, cov = body_maps(f)
    hair_w, beard_w, lip_w, hair_h = (fields[..., i] for i in range(4))
    m = cov > 0

    def V(q, seed=0):
        out = np.zeros(q.shape[:-1], np.float32)
        out[m] = N.value3(q[m], seed)
        return out

    def F(q, octaves=4, seed=0):
        out = np.zeros(q.shape[:-1], np.float32)
        out[m] = N.fbm3(q[m], octaves, seed)
        return out

    skin, _ = load_rgb(SKIN, S)
    lin = srgb_to_lin(skin)
    # Warmer, redder and more saturated than the stock map: the references' skin sits
    # around sRGB (178, 110, 69) in light, a painted tan rather than a photographic one.
    lin = lin * np.array([1.0, 0.81, 0.64]) * 0.92
    lum = lin.mean(-1, keepdims=True)
    lin = lum + (lin - lum) * 1.15
    p = pos
    # Sponge-painted mottle in 3D (no seams): broad patches, finer blotches a few mm
    # across, and a hue drift that makes some blotches ruddier and others more golden.
    mott = F(p * 9.0, 3, seed=3)[..., None]
    blotch = F(p * 32.0, 2, seed=4)[..., None]
    huem = F(p * 14.0, 2, seed=5)[..., None]
    pores = V(p * 95.0, seed=6)[..., None]
    lin = lin * (0.88 + 0.24 * mott) * (0.84 + 0.32 * blotch) * (0.94 + 0.12 * pores)
    lin = lin * (1 + 0.16 * (huem - 0.5) * np.array([1.0, -0.4, -0.8]))
    ax = np.abs(p[..., 0])

    def blob(cx, cy, cz, r):
        d2 = (ax - cx) ** 2 + (p[..., 1] - cy) ** 2 + (p[..., 2] - cz) ** 2
        return np.exp(-d2 / (r * r))

    flush = 0.55 * blob(0.52, 7.78, 1.25, 0.30) + 0.45 * blob(0.0, 7.68, 1.70, 0.16) + 0.6 * blob(0.95, 8.0, 0.45, 0.35)
    flush = np.clip(flush, 0, 1)[..., None]
    lin = lin * (1 - 0.22 * flush * np.array([0.0, 0.55, 0.6]))
    # Stubble: mostly a cool shadow tone, with fine grain.
    beard = smooth(0.0, 1.0, beard_w)[..., None]
    dots = V(p * 140.0, seed=11)[..., None]
    dots2 = V(p * 70.0, seed=12)[..., None]
    marks = smooth(0.45, 0.85, 0.6 * dots + 0.4 * dots2)
    shadow = np.array([0.42, 0.40, 0.42])
    lin = lin * (1 - beard * 0.42 * (1 - shadow))
    lin = lin * (1 - beard * 0.22 * marks)
    # Lips.
    lip = smooth(0.15, 0.85, lip_w)[..., None]
    lin = lin * (1 - lip * 0.16) * (1 + lip * np.array([0.04, -0.05, -0.04]))
    # Hair cap with strands radiating from the crown.
    crown = np.array([0.12, 8.92, -0.10])
    d = p - crown
    phi = np.arctan2(d[..., 0], d[..., 2])
    r = np.linalg.norm(d, axis=-1)
    strands = V(np.stack([np.cos(phi) * 26, np.sin(phi) * 26, r * 2.5], -1), seed=21)
    strands2 = V(np.stack([np.cos(phi) * 60, np.sin(phi) * 60, r * 4.0], -1), seed=22)
    clumps = F(np.stack([np.cos(phi) * 5, np.sin(phi) * 5, r * 1.6], -1), 3, seed=23)
    # Painted clumps rather than combed streaks: lumpy 3D noise a few mm across breaks
    # the strands into tufts with lighter tips, like the references' hair.
    tufts = F(p * 40.0, 2, seed=24)
    tone = np.clip(0.40 * clumps + 0.15 * strands + 0.10 * strands2 + 0.45 * tufts, 0, 1)[..., None]
    hair = HAIR_DARK + (HAIR_LIGHT * 1.35 - HAIR_DARK) * smooth(0.30, 0.80, tone) ** 1.3
    edge_noise = F(p * 14.0, 3, seed=31)
    hm = smooth(0.0, 0.10, hair_h + 0.05 * (edge_noise - 0.5) + 0.02)[..., None]
    hm = hm * (hair_w > 0.001)[..., None]
    # A thinner, lighter fringe of hair just past the line, like scalp showing through.
    halo = (smooth(-0.07, 0.0, hair_h + 0.05 * (edge_noise - 0.5)) * (1 - hm[..., 0]))[..., None]
    lin = lin * (1 - halo * 0.45 * (0.4 + 0.6 * strands2[..., None]))
    lin = lin * (1 - hm) + hair * hm
    # Brows and lash line transferred from the CC0 proxies.
    # Bold, drawn features: thick dark brows and a heavy lash line read at a small face size.
    for name, col, gain, blur in (("brow", HAIR_DARK * 0.8, 2.6, 1.8), ("lash", np.array([0.016, 0.011, 0.009]), 2.4, 1.3)):
        tex_path = str(f[f"{name}_tex"])
        rgb, alpha = load_rgb(tex_path)
        if alpha is None:
            alpha = 1 - rgb.mean(-1)
        src = np.concatenate([rgb * alpha[..., None], alpha[..., None]], -1)
        out = uvgl.transfer(src, f[f"{name}_texuv"], f[f"{name}_skinuv"], S)
        a = np.clip(cv2.GaussianBlur(out[..., 3], (0, 0), blur) * gain, 0, 1)[..., None]
        if name == "brow":
            a = a * (0.75 + 0.25 * strands2[..., None])
        lin = lin * (1 - a) + col * a
    rgb = lin_to_srgb(lin)
    rgb = uvgl.dilate(rgb, cov, 6)
    save(TEX / "skin_albedo.png", rgb)
    save(TEX / "debug_fields.png", np.stack([hair_w, beard_w, lip_w], -1))
    return rgb


def uv_islands(faces, uv):
    """Group quads that share a (vertex, uv) corner; returns an island id per face."""
    parent = np.arange(len(faces))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    seen = {}
    for fi in range(len(faces)):
        for c in range(faces.shape[1]):
            k = (int(faces[fi, c]), round(float(uv[fi, c, 0]), 4), round(float(uv[fi, c, 1]), 4))
            if k in seen:
                ra, rb = find(fi), find(seen[k])
                if ra != rb:
                    parent[ra] = rb
            else:
                seen[k] = fi
    return np.array([find(i) for i in range(len(faces))])


def sweater_mask(h, w):
    """Texture-space mask of the garment's top islands (torso and both sleeves).

    The islands are told apart by where they sit on the seated body: the sweater's
    islands average well above the seat (z > 0.25), the jeans' below it."""
    d = np.load(BUILD / "char/seated_down.npz")
    faces, uv, pos = d["cloth_hi.faces"], d["cloth_hi.uv"], d["cloth_hi.pos"]
    isl = uv_islands(faces, uv)
    cz = pos[faces].mean(1)[:, 2]
    mask = np.zeros((h, w), np.uint8)
    for r in np.unique(isl):
        m = isl == r
        if cz[m].mean() < 0.25:
            continue
        for q in uv[m]:
            pts = np.stack([q[:, 0] * w, (1 - q[:, 1]) * h], -1)
            cv2.fillPoly(mask, [np.round(pts * 4).astype(np.int32)], 1, shift=2)
    return cv2.dilate(mask, np.ones((7, 7), np.uint8)).astype(bool)


def paint_cloth():
    d = mh.ASSETS / "clothes/male_casualsuit02"
    base, _ = load_rgb(d / "male_casualsuit02_diffuse.png", S)
    ao, _ = load_rgb(d / "male_casualsuit02_ao.png", S)
    h, w = base.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / w
    v = 1 - yy / h
    hsv = cv2.cvtColor(np.uint8(base * 255), cv2.COLOR_RGB2HSV).astype(np.float32)
    orange = (hsv[..., 0] > 5) & (hsv[..., 0] < 25) & (hsv[..., 1] > 120)
    darkblue = (hsv[..., 2] < 120) & (hsv[..., 0] > 100) & (hsv[..., 0] < 125) & (hsv[..., 1] > 150)
    top = sweater_mask(h, w)
    rib = cv2.dilate((darkblue & top).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    hem = cv2.dilate((orange & top & (v > 0.52) & (v < 0.64)).astype(np.uint8), np.ones((41, 9), np.uint8)).astype(bool)
    # Olive knit: stitches as small chevrons, rows of heathered yarn.
    sweater = np.array([0.058, 0.078, 0.17])   # faded navy: complements the warm light and skin
    # Chunky stitches (about 1.5 cm) so the knit survives the 512-texel display map.
    cols = np.sin(u * 2 * np.pi * 110)
    rows = np.sin(v * 2 * np.pi * 150 + 0.8 * np.sign(cols))
    stitch = 0.5 + 0.25 * cols + 0.25 * rows
    heather = N.fbm2(u * 90, v * 90, 3, seed=5)
    speck = N.value2(u * 700, v * 700, seed=6)
    knit = 0.80 + 0.22 * stitch + 0.14 * (heather - 0.5) + 0.10 * (speck - 0.5)
    lin = sweater * knit[..., None]
    ribs = 0.78 + 0.32 * (0.5 + 0.5 * np.sin(u * 2 * np.pi * 200))
    ribmask = (rib | hem)[..., None]
    lin = np.where(ribmask, sweater * 0.85 * ribs[..., None], lin)
    lin = lin * (0.55 + 0.45 * srgb_to_lin(ao))
    jeans = srgb_to_lin(base) * np.array([0.8, 0.85, 0.95])
    lin = np.where(top[..., None], lin, jeans)
    rgb = lin_to_srgb(lin)
    save(TEX / "cloth_albedo.png", rgb)
    return rgb


def paint_eyes():
    eye, _ = load_rgb(mh.ASSETS / "eyes/materials/brown_eye.png")
    lin = srgb_to_lin(eye)
    lum = lin.mean(-1, keepdims=True)
    sclera = lum > 0.35
    lin = np.where(sclera, lin * np.array([0.74, 0.70, 0.66]), lin * np.array([0.75, 0.62, 0.50]) * 0.55)
    save(TEX / "eye_albedo.png", lin_to_srgb(lin))


if __name__ == "__main__":
    paint_skin()
    paint_cloth()
    paint_eyes()
    print("ok")
