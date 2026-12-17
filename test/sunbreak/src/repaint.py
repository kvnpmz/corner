"""Derived artwork from Afterrain's painted sheet (`oil.png`).

The jacket front art paints a corduroy collar round a V of turtleneck.
Sunbreak models the collar and the neck of the knit, so the painted flaps
are removed (`front`), a clean ribbed V is painted back under the neck with
stitched lapel edges and the badge is moved out from under the collar point
(`front_v`). The modelled collar gets corduroy drawn after the painted flap
(`corduroy`).
"""

import cv2 as cv
import numpy as np


def front(co):
    """Jacket front without the painted collar and V (float RGB, 0..1)."""
    art = np.float32(co[627:1254, :627] * 255)
    H, W = art.shape[:2]
    yy, xx = np.mgrid[:H, :W]
    cx = 315
    vee = (np.abs(xx - cx) < 108 - yy * 0.45) & (yy < 236)
    flaps = (yy < 178 - 0.10 * np.abs(xx - cx)) & (np.abs(xx - cx) < 262)
    mask = cv.dilate((vee | flaps).astype(np.uint8), np.ones((11, 11), np.uint8))
    small = cv.resize(art, (W // 3, H // 3), interpolation=cv.INTER_AREA)
    msmall = cv.resize(mask, (W // 3, H // 3), interpolation=cv.INTER_NEAREST)
    fill = cv.inpaint(np.uint8(small), msmall, 9, cv.INPAINT_TELEA)
    fill = cv.resize(fill, (W, H), interpolation=cv.INTER_CUBIC).astype(np.float32)
    patch = art[540:620, 380:600]
    grain = patch - cv.GaussianBlur(patch, (0, 0), 6)
    tile = np.tile(grain, (H // grain.shape[0] + 1, W // grain.shape[1] + 1, 1))[:H, :W]
    filled = np.clip(fill + tile * 0.9, 0, 255)
    m = cv.GaussianBlur(mask.astype(np.float32), (0, 0), 3)[..., None]
    out = art * (1 - m) + filled * m
    band = art[300:420, 270:360]
    for y0 in range(0, 300, 120):
        seg = band[: min(120, 300 - y0)]
        mm = m[y0 : y0 + len(seg), 270:360]
        out[y0 : y0 + len(seg), 270:360] = out[y0 : y0 + len(seg), 270:360] * (1 - mm) + seg * mm
    return np.clip(out, 0, 255) / 255.0


def front_v(co, depth=205, slope=0.9, cap=150):
    """Closed front (as `front`) with a clean V of navy knit painted back in
    under the neck, edged by stitched lapels. The collar itself is modelled."""
    art = np.float32(co[627:1254, :627] * 255)
    out = np.float32(front(co) * 255)
    H, W = art.shape[:2]
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    d = np.abs(xx - 315)
    half = np.minimum(8 + (depth - yy) * slope, cap)
    knit = art[2:88, 262:368]
    knit = np.concatenate([knit, knit[::-1]], 0)
    kt = np.tile(knit, (H // knit.shape[0] + 1, W // knit.shape[1] + 1, 1))[:H, :W]
    # Vertical ribs like the modelled turtleneck above it.
    kt = kt * 1.15 * (1 + 0.20 * np.cos(2 * np.pi * (xx - 315) / 17))[..., None]
    kv = np.clip((half - d) / 2.5, 0, 1) * (yy < depth)
    kv = cv.GaussianBlur(kv.astype(np.float32), (0, 0), 0.8)[..., None]
    # The knit darkens down into the V, in the shadow of the jacket.
    kt = kt * (1 - 0.25 * np.clip(yy / depth, 0, 1))[..., None]
    out = out * (1 - kv) + kt * kv
    # The badge moves down and out from under the modelled collar point.
    y0, y1, x0, x1 = 186, 254, 428, 576
    badge = out[y0:y1, x0:x1].copy()
    base = out[y0 - 70:y0 - 2, x0:x1].copy()
    out[y0:y1, x0:x1] = base
    dy, dx = 34, 10
    patch = art[y0:y1, x0:x1]
    gold = np.clip((patch[..., 0] - patch[..., 2] - 70) / 40, 0, 1)
    gold = cv.GaussianBlur(gold.astype(np.float32), (0, 0), 1.0)[..., None]
    dst = out[y0 + dy:y1 + dy, x0 + dx:x1 + dx]
    out[y0 + dy:y1 + dy, x0 + dx:x1 + dx] = dst * (1 - gold) + badge * gold
    # Lapel edge: a lighter folded band with a dark line inside.
    band = np.clip(1 - np.abs(d - half - 6) / 6, 0, 1) * (yy < depth + 6)
    line = np.clip(1 - np.abs(d - half - 1) / 1.6, 0, 1) * (yy < depth + 4)
    out = out * (1 + 0.22 * band[..., None]) * (1 - 0.45 * line[..., None])
    return np.clip(out, 0, 255) / 255.0


def corduroy(co, w=48, h=32, wales=10):
    """Collar cloth after the painted flap: wales running along the collar,
    a lighter stitched piping at the outer edge (top rows = outer edge, as
    textures are uploaded flipped) and the painting's own colour drift."""
    art = co[627:1254, :627]
    patch = np.concatenate([art[28:112, 96:192], art[28:112, 436:532][:, ::-1]], 1)
    drift = cv.resize(cv.GaussianBlur(patch, (0, 0), 6), (w, h), interpolation=cv.INTER_AREA)
    drift = drift / drift.reshape(-1, 3).mean(0) * np.array([0.335, 0.185, 0.103], np.float32)
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    v = 1 - (yy + 0.5) / h
    rng = np.random.default_rng(5)
    wob = 0.06 * np.sin(2 * np.pi * xx / w * 2 + 1.3)
    wale = 1 + 0.20 * np.cos(2 * np.pi * (v * wales + wob)) + 0.05 * rng.standard_normal((h, w))
    out = drift * wale[..., None]
    piping = np.clip((v - 0.88) / 0.04, 0, 1)
    out = out * (1 + 0.30 * piping[..., None])
    stitch = (np.abs(v - 0.93) < 0.018) & ((xx.astype(int) // 2) % 2 == 0)
    out[stitch] *= 0.62
    return np.ascontiguousarray(out.astype(np.float32))
