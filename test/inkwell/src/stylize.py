"""Painter pass: turn a baked Cycles light map into a painted texture.

baked (linear, light only) is recombined with the albedo. The light is regraded the
way a painter simplifies it (a firmer terminator, cool shadows, warm lights, a lifted floor),
mottled in texture space so the marks stick to the surface, then recombined, reduced to a
chosen texel density and re-expanded with soft-edged texels.
"""
from pathlib import Path

import cv2
import numpy as np

import noise as N

cv2.setNumThreads(8)


def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def read_exr(path):
    """Read a bake EXR as scene-linear RGB.

    Blender saves the bake images in their default sRGB colour space, so the floats in the
    file are sRGB-encoded (and extend past 1.0). Calibrated against Blender's own reader:
    a 3.0 sun on a grey plane stores 0.980 in the file and decodes to 3/pi = 0.955."""
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if im is None:
        raise FileNotFoundError(path)
    v = np.maximum(im[..., :3][..., ::-1].astype(np.float32), 0)
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4).astype(np.float32)


def read_png(path, size=None):
    im = cv2.imread(str(path), cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32) / 255
    if size and im.shape[0] != size:
        im = cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA)
    return im


def write_png(path, rgb):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), np.uint8(np.clip(rgb, 0, 1)[..., ::-1] * 255 + 0.5))


def coverage(baked):
    return (baked.max(-1) > 1e-6).astype(np.float32)


def soft_texels(img, scale):
    """Nearest-neighbour blocks with their edges eased over ~30% of a texel."""
    h, w = img.shape[:2]
    H, W = h * scale, w * scale
    ys = (np.arange(H) + 0.5) / scale - 0.5
    xs = (np.arange(W) + 0.5) / scale - 0.5

    def coords(t, n):
        i = np.floor(t)
        f = t - i
        f = np.clip((f - 0.35) / 0.30, 0, 1)
        f = f * f * (3 - 2 * f)
        return np.clip(i, 0, n - 1).astype(int), np.clip(i + 1, 0, n - 1).astype(int), f

    y0, y1, fy = coords(ys, h)
    x0, x1, fx = coords(xs, w)
    a = img[y0][:, x0] * (1 - fx)[None, :, None] + img[y0][:, x1] * fx[None, :, None]
    b = img[y1][:, x0] * (1 - fx)[None, :, None] + img[y1][:, x1] * fx[None, :, None]
    return a * (1 - fy)[:, None, None] + b * fy[:, None, None]


def grow(img, mask, iters=6):
    img = img.copy()
    m = mask.astype(np.float32)
    k = np.ones((3, 3), np.float32)
    for _ in range(iters):
        s = cv2.filter2D(img * m[..., None], -1, k)
        n = cv2.filter2D(m, -1, k)
        g = (m < 0.5) & (n > 0)
        img[g] = s[g] / n[g][:, None]
        m = np.maximum(m, g.astype(np.float32))
    return img


def paint(baked, albedo_srgb, *, exposure=1.0, texels=512, scale=4, terminator=0.35, shadow=(0.80, 0.86, 1.12),
          light=(1.06, 1.0, 0.92), floor=0.12, mottle=0.10, mottle_scale=24.0, seed=1, chroma=1.08,
          pivot=0.3, contrast=0.65, family=1.5, tint_sat=1.0, keep_detail=0.0, raw=False):
    """Return an sRGB texture of size texels*scale.

    The light is regraded in stops around one pivot shared by every asset in the shot, so
    the character and the set keep their relationships:
      contrast  scales the range (0.7 turns a 7:1 sun-to-shade ratio into about 4:1),
      terminator pulls values into a light family and a shadow family `family` stops either
                side of the pivot, firming the turn of form the way a painter simplifies it,
      floor     lifts the darkest light by a fraction of the pivot (painted shadows stay open),
      shadow/light  cool the shadow family and warm the light family,
      tint_sat  scales how much of the lights' own colour reaches the surface (skin under a
                low orange sun otherwise goes to saturated orange)."""
    size = baked.shape[0]
    cov = coverage(baked)
    alb = srgb_to_lin(cv2.resize(albedo_srgb, (size, size), interpolation=cv2.INTER_AREA))
    light_map = baked * exposure          # bakes hold light only; colour comes from albedo
    lit = alb * light_map
    if raw:
        out = lit
    else:
        lum = light_map.mean(-1, keepdims=True)
        tint = 1 + (light_map / np.maximum(lum, 1e-4) - 1) * tint_sat
        mid = np.log2(pivot)
        x = (np.log2(np.maximum(lum, 1e-5)) - mid) * contrast
        k = 1 + 2 * terminator
        y = x * (1 - terminator) + family * np.tanh(k * x / family) * terminator
        lum2 = 2 ** (mid + y) + floor * pivot
        t = np.clip((y + family) / (2 * family), 0, 1)
        temp = np.array(shadow) * (1 - t) + np.array(light) * t
        out = alb * lum2 * tint * temp
        if keep_detail:
            out = out * (1 - keep_detail) + lit * keep_detail
    if not raw:
        # Mottle in texture space: broad value drift and a finer, slightly coloured grain.
        yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
        m1 = N.fbm2(xx * mottle_scale, yy * mottle_scale, 3, seed=seed)
        m2 = N.value2(xx * mottle_scale * 6, yy * mottle_scale * 6, seed=seed + 7)
        hue = N.value2(xx * mottle_scale * 2, yy * mottle_scale * 2, seed=seed + 13)
        out = out * (1 + mottle * (m1 - 0.5) * 2)[..., None]
        out = out * (1 + 0.6 * mottle * (m2 - 0.5))[..., None]
        out = out * (1 + 0.5 * mottle * (hue - 0.5)[..., None] * np.array([1.0, -0.3, -0.8]))
        lum = out.mean(-1, keepdims=True)
        out = lum + (out - lum) * chroma
    srgb = lin_to_srgb(out)
    srgb = grow(srgb, cov > 0, 10)
    small = cv2.resize(srgb, (texels, texels), interpolation=cv2.INTER_AREA)
    return soft_texels(small, scale) if scale > 1 else small
