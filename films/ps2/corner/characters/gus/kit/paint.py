"""Painterly pass: Kuwahara filter (flat brushed tones), soft ink on edges, matte tone curve.
Usage: python3 kit/paint.py in.png out.png [radius]"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter, sobel, gaussian_filter
src, dst = sys.argv[1], sys.argv[2]
r = int(sys.argv[3]) if len(sys.argv) > 3 else 4
a = np.asarray(Image.open(src).convert("RGB"), np.float32) / 255
lum = a @ np.array([0.299, 0.587, 0.114])
k = r + 1
def box(x): return uniform_filter(x, size=(k, k) + (() if x.ndim == 2 else (1,)), mode="reflect")
m, m2, mu = box(a), box(lum * lum), box(lum)
var = m2 - mu * mu

best = None; out = np.zeros_like(a); bv = np.full(lum.shape, 1e9)
h = r // 2
for dy in (-h, h):
    for dx in (-h, h):
        v = np.roll(var, (dy, dx), (0, 1)); mm = np.roll(m, (dy, dx), (0, 1))
        sel = v < bv; bv = np.where(sel, v, bv); out[sel] = mm[sel]

g = np.hypot(sobel(gaussian_filter(lum, 1.2), 0), sobel(gaussian_filter(lum, 1.2), 1))
ink = np.clip((g - 0.08) * 2.2, 0, 0.35)[..., None]
out = out * (1 - ink) + out * 0.35 * ink

out = 0.04 + 0.92 * (1 - (1 - out) ** 1.15)
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(dst)
