"""Image finish shared by stills and the film: supersample down, glow, grade, soft focus, grain."""
from pathlib import Path

import cv2
import numpy as np

cv2.setNumThreads(8)


def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def finish(rgb, *, frame=0, out_w=720, glow=0.22, glow_thresh=0.72, soften=0.55, grain=0.012,
           lift=0.025, warm=(1.02, 1.0, 0.96), sat=1.0, contrast=1.0, vignette=0.18, gain=1.0):
    """rgb: float sRGB (H, W, 3), any size with the 9:16 aspect. Returns uint8 RGB at out_w."""
    h, w = rgb.shape[:2]
    out_h = out_w * 16 // 9
    if w != out_w:
        rgb = cv2.resize(rgb, (out_w, out_h), interpolation=cv2.INTER_AREA)
    lin = srgb_to_lin(rgb)
    bright = np.maximum(lin - glow_thresh * 0.5, 0)
    small = cv2.resize(bright, (out_w // 4, out_h // 4), interpolation=cv2.INTER_AREA)
    g = cv2.GaussianBlur(small, (0, 0), 3.0) * 0.6 + cv2.GaussianBlur(small, (0, 0), 10.0) * 0.8
    lin = lin + glow * cv2.resize(g, (out_w, out_h), interpolation=cv2.INTER_CUBIC)
    lin = lin * np.array(warm) * gain
    s = lin_to_srgb(lin)
    if contrast != 1.0:
        s = 0.5 + (s - 0.5) * contrast
    lum = s.mean(-1, keepdims=True)
    s = lum + (s - lum) * sat
    s = lift + s * (1 - lift)
    if vignette:
        yy, xx = np.mgrid[0:out_h, 0:out_w].astype(np.float32)
        r = ((xx / out_w - 0.5) ** 2 * 1.2 + (yy / out_h - 0.45) ** 2) * 2.2
        s = s * (1 - vignette * np.clip(r, 0, 1) ** 1.5)[..., None]
    if soften:
        s = cv2.GaussianBlur(s, (0, 0), soften)
    if grain:
        rng = np.random.default_rng(1000 + frame)
        n = rng.standard_normal((out_h // 2, out_w // 2)).astype(np.float32)
        n = cv2.resize(n, (out_w, out_h), interpolation=cv2.INTER_LINEAR)
        s = s + grain * n[..., None]
    return np.uint8(np.clip(s, 0, 1) * 255 + 0.5)


def load(path):
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if im.dtype == np.uint8:
        return im[..., :3][..., ::-1].astype(np.float32) / 255
    return lin_to_srgb(im[..., :3][..., ::-1].astype(np.float32))


def save(path, rgb8):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), rgb8[..., ::-1])
