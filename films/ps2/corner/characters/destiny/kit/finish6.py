"""finish6.py - the refstyle6 painted finish, run on the raw render BEFORE post.py's pixel grid.

  brush : light Kuwahara (flat painted micro-detail, edges kept), no ink lines
  glow  : highlights blurred and screen-blended back (soft bloom haze)
  grade : contrast S-curve, cooler neutrals, greens deepened, warm skin kept

usage: python3 kit/finish6.py IN.png OUT.png [brush_radius] [glow] [grade 0..1]
"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter, gaussian_filter
src, dst = sys.argv[1], sys.argv[2]
r = int(sys.argv[3]) if len(sys.argv) > 3 else 3
glow = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
grade = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
a = np.asarray(Image.open(src).convert("RGB"), np.float32) / 255

if r > 0:
    lum = a @ np.array([0.299, 0.587, 0.114]); k = r + 1
    m = uniform_filter(a, (k, k, 1)); mu = uniform_filter(lum, k); var = uniform_filter(lum * lum, k) - mu * mu
    out = np.zeros_like(a); bv = np.full(lum.shape, 1e9); h = max(1, r // 2)
    for dy in (-h, h):
        for dx in (-h, h):
            v = np.roll(var, (dy, dx), (0, 1)); sel = v < bv
            bv = np.where(sel, v, bv); out[sel] = np.roll(m, (dy, dx), (0, 1))[sel]
    a = 0.6 * out + 0.4 * a

if grade:
    lum = (a @ np.array([0.299, 0.587, 0.114]))[..., None]
    sat = a.max(2, keepdims=True) - a.min(2, keepdims=True)
    neutral = np.clip(1 - sat * 4, 0, 1)
    a = a * (1 - 0.12 * grade * neutral * np.array([0.6, 0.1, -0.5]))
    green = np.clip((a[..., 1:2] - np.maximum(a[..., :1], a[..., 2:])) * 6, 0, 1)
    a = a * (1 - 0.18 * grade * green)
    lg = (a @ np.array([0.299, 0.587, 0.114]))[..., None]
    a = lg + (a - lg) * (1 - 0.35 * grade * green)
    a = lum + (a - lum) * (1 - 0.28 * grade)
    s = np.clip(a, 0, 1); a = s + 0.18 * grade * (s - s * s) * (2 * s - 1) * 2

if glow:
    hi = np.clip(a - 0.62, 0, 1) * 2.6
    bl = gaussian_filter(hi, (14, 14, 0)) + 0.5 * gaussian_filter(hi, (40, 40, 0))
    a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(glow * bl, 0, 1))
Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(dst)
