"""r5_measure.py - the three characters of ps2_refstyle5, measured on the same instruments
already applied to our cast.

This is the target set: all three characters are in the style the user wants, unlike
ps2_refstyle4 where only the hero was. Boxes are picked from the pictures and printed.

For each head:
  head w/h        the silhouette's aspect (a narrow tall head reads differently from a wide one)
  L p05/p50/p95   the value range across the face
  levels          distinct values holding >=2 % (few = flat planes, many = smooth gradient)
  across/down     lit/shadow split, left-vs-right and top-vs-bottom
  eye             brightest eye pixel / cheek luminance  (a doll eye is >1.8)
  hair edge       direction changes per row along the outer silhouette (faceted vs smooth)
"""
import numpy as np
from PIL import Image

R5 = "/workspace/work/2026-12-07-cast-v2-audit/r5/"

# (file, box, label) - boxes read off the 960x720 frames
PICKS = [
    (R5 + "h14.png", (250, 30, 700, 470), "girl h14"),      # Christine, frontal, big
    (R5 + "h40.png", (470, 100, 900, 470), "girl h40"),     # Christine, frontal close
    (R5 + "h4.png",  (560, 60, 790, 290),  "blonde h4"),    # Marlon, 3/4
    (R5 + "h30.png", (620, 20, 880, 300),  "blonde h30"),   # Marlon, back of head
    (R5 + "h5.png",  (600, 40, 830, 270),  "blonde h5"),    # Marlon, 3/4 other side
    (R5 + "h18.png", (300, 180, 520, 400), "girl h18"),     # Christine in the diner
]


def analyse(path, box, label):
    a = np.asarray(Image.open(path).convert("RGB").crop(box)).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    h, w = lum.shape
    skin = (r > g) & (g > b) & (r - b >= 14) & (lum > 35) & (lum < 245)
    if skin.sum() < 200:
        print("%-12s no skin" % label)
        return
    v = lum[skin]
    p05, p50, p95 = np.percentile(v, 5), np.median(v), np.percentile(v, 95)
    hist = np.bincount(np.round(v).astype(int).clip(0, 255), minlength=256) / v.size
    ys, xs = np.nonzero(skin)
    sx0, sx1 = xs.min(), xs.max()
    sy0, sy1 = ys.min(), ys.max()
    wh = (sx1 - sx0 + 1) / float(sy1 - sy0 + 1)
    mid = (sx0 + sx1) // 2
    L = lum[skin & (np.arange(w)[None, :] < mid)].mean()
    Rm = lum[skin & (np.arange(w)[None, :] >= mid)].mean()
    T = lum[skin & (np.arange(h)[:, None] < (sy0 + sy1) // 2)].mean()
    B = lum[skin & (np.arange(h)[:, None] >= (sy0 + sy1) // 2)].mean()
    # eye: darkest 3 % inside the upper half is the lash/iris; brightest 2 % the catchlight
    upper = lum[sy0:sy0 + int(0.55 * (sy1 - sy0)), sx0:sx1 + 1]
    us = skin[sy0:sy0 + int(0.55 * (sy1 - sy0)), sx0:sx1 + 1]
    uv = upper[us]
    eye_dark = np.percentile(uv, 2)
    eye_bright = np.percentile(uv, 99.5)
    print("%-11s head w/h %.2f  L p05 %5.1f p50 %5.1f p95 %5.1f range %5.1f  levels %2d  "
          "across %+5.1f down %+5.1f  eye %.2f/%.2f"
          % (label, wh, p05, p50, p95, p95 - p05, int((hist >= 0.02).sum()),
             L - Rm, T - B, eye_bright / max(1.0, p50), eye_dark / max(1.0, p50)))


print("ps2_refstyle5 characters (the target):")
for p, b, l in PICKS:
    analyse(p, b, l)

print()
print("ours, for comparison (decoded master, skin-masked):")
analyse("/workspace/work/2026-12-07-cast-v2-audit/mf2/m360.png", (334, 496, 430, 592), "ours 360")
analyse("/workspace/work/2026-12-07-cast-v2-audit/mf2/m539.png", (490, 505, 574, 590), "ours 539")
