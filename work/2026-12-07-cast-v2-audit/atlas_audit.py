"""atlas_audit.py - what the P-I-N-T-E-D face and shirt actually contain, independent of lighting.

The delivered image mixes paint with lighting, so it cannot say whether a value comes from the
atlas or from the sun. The atlas is the part we control, so it is measured directly:

  face region   distinct values >=1 %, darkest/brightest, and the eye's own size in atlas px and mm
  sclera        the painted sclera's luminance against the mid-skin value: the number that makes
                a PS2 eye a dark slot and a doll eye a bright almond
  iris          painted iris diameter in mm, against a human 11-12 mm
  shirt         neighbour-difference statistics: how much the paint varies pixel to pixel, and at
                what spatial scale. A 1 px weave on a 256 px tile is ~4 mm on a 1 m shirt, which
                at 80 px of figure height is sub-pixel and aliases into confetti.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
import cast as C

fig = C.Figure(name="carl", height=1.82, build="average", skin="dark",
               shirt="#C8C4B8", trousers="#38495E", hair="#1E1611", shoe="#241F1A", seed=3)
img = fig.atlas()
S = img.shape[0]


def rect(key):
    u0, v0, u1, v1 = C.REG[key]
    return int(round(u0 * S)), int(round(v0 * S)), int(round(u1 * S)), int(round(v1 * S))


x0, y0, x1, y1 = rect("face")
f = img[y0:y1, x0:x1]
lum = 0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]
v = (lum * 255).round().astype(int)
hist = np.bincount(v.ravel(), minlength=256) / v.size
print("face region %d x %d px (%.1f px per head-width-mm)" % (x1 - x0, y1 - y0, (x1 - x0) / 168.6))
print("  distinct 8-bit levels holding >=1 %% of the face: %d" % int((hist >= 0.01).sum()))
print("  luminance min %3d  p05 %3d  p50 %3d  p95 %3d  max %3d" %
      (v.min(), np.percentile(v, 5), np.percentile(v, 50), np.percentile(v, 95), v.max()))
levels = np.sort(np.nonzero(hist >= 0.01)[0])
print("  the levels that matter: %s" % ", ".join(str(x) for x in levels))

# the painted eye: sclera value from cast.py feat["sclera"] = (0.72, 0.67, 0.60)
sk = C.SKINS["dark"]
scl = 0.299 * 0.72 + 0.587 * 0.67 + 0.114 * 0.60
skin_mid = 0.299 * sk[2][0] + 0.587 * sk[2][1] + 0.114 * sk[2][2]
print("  painted sclera L %.0f vs mid-skin L %.0f  -> ratio %.2f" %
      (scl * 255, skin_mid * 255, scl / skin_mid))
print("  painted iris diameter %.1f mm (human 11-12 mm); eye opening %.1f x %.1f mm" %
      (2 * 0.032 * fig.head_h * 1000, 2 * 0.060 * fig.head_h * 1000, 2 * 0.027 * fig.head_h * 1000))
print("  mouth: painted half-width %.1f mm -> width %.1f mm (head 168.6 mm wide)" %
      (0.082 * fig.head_h * 1000, 2 * 0.082 * fig.head_h * 1000))

# shirt tile
x0, y0, x1, y1 = rect("shirt")
s = img[y0:y1, x0:x1]
sl = 0.299 * s[..., 0] + 0.587 * s[..., 1] + 0.114 * s[..., 2]
d = np.abs(np.diff(sl, axis=1))
print()
print("shirt region %d x %d px  L p05 %3.0f p95 %3.0f  (range %.0f)" %
      (x1 - x0, y1 - y0, np.percentile(sl, 5) * 255, np.percentile(sl, 95) * 255,
       (np.percentile(sl, 95) - np.percentile(sl, 5)) * 255))
print("  |dL/dx| median %.1f/255  p95 %.1f/255  max %.1f/255" %
      (np.median(d) * 255, np.percentile(d, 95) * 255, d.max() * 255))
print("  |dL/dx| > 8/255 on %.1f %% of pixels (sub-pixel weave = aliasing)" % (100 * (d > 8 / 255).mean()))
# spatial scale: the autocorrelation's first zero crossing along x
row = sl - sl.mean()
ac = np.correlate(row[8], row[8], mode="full")[len(row[8]) - 1:]
ac /= ac[0]
zc = np.argmax(ac < 0)
print("  horizontal autocorrelation first zero at %d px -> feature scale ~%d px" % (zc, max(1, zc)))
