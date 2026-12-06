"""The sun / sky-fill ratio on the road: the darkest and brightest road pixels in a road-only window,
with the warm grade undone numerically (the grade is a soft light, it preserves black)."""
import sys
import numpy as np
from PIL import Image

TINT = np.array([255.0, 210.0, 160.0]) / 255.0
A = 0.12


def softlight(v, g):
    d = np.where(v < 0.25, ((16 * v - 12) * v + 4) * v, np.sqrt(np.clip(v, 0, None)))
    return np.where(g <= 0.5, v - (1 - 2 * g) * v * (1 - v), v + (2 * g - 1) * (d - v))


def ungrade(c, g):
    lo, hi = 0.0, 1.0
    t = c / 255.0
    for _ in range(60):
        mid = (lo + hi) / 2
        v = (1 - A) * mid + A * float(softlight(np.array(mid), np.array(g)))
        if v < t:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2 * 255


def lin(c):
    c = np.asarray(c, dtype=float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
y0, y1, x0, x1 = 760, 1180, 620, 1500
w = img[y0:y1, x0:x1].reshape(-1, 3)
mx, mn = w.max(axis=1), w.min(axis=1)
grey = (mx - mn) < 16  # the road is neutral; the paint line and props are not
w = w[grey]
luma = 0.2126 * w[:, 0] + 0.7152 * w[:, 1] + 0.0722 * w[:, 2]
p10, p90 = np.percentile(luma, 10), np.percentile(luma, 90)
lit = w[luma >= p90].mean(axis=0)
shd = w[luma <= p10].mean(axis=0)
lit_pre = np.array([ungrade(lit[i], TINT[i]) for i in range(3)])
shd_pre = np.array([ungrade(shd[i], TINT[i]) for i in range(3)])
ratio = lin(shd_pre).mean() / lin(lit_pre).mean()
print("road window %d,%d..%d,%d  grey px %d" % (x0, y0, x1, y1, len(w)))
print("lit   #%02X%02X%02X  (before the grade #%02X%02X%02X)" % (*lit.astype(int), *lit_pre.astype(int)))
print("shade #%02X%02X%02X  (before the grade #%02X%02X%02X)" % (*shd.astype(int), *shd_pre.astype(int)))
print("sky fill / key = %.3f   (spec 0.25-0.35)" % ratio)
print("luma lit %.0f  shade %.0f  (post-grade)" % (
    0.2126 * lit[0] + 0.7152 * lit[1] + 0.0722 * lit[2],
    0.2126 * shd[0] + 0.7152 * shd[1] + 0.0722 * shd[2]))
