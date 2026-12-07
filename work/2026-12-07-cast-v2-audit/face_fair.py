"""face_fair.py - face value structure, reference vs DELIVERED frame, on tight head boxes.

Both inputs are game-style renders, so the comparison is like for like (a preview's flat shading
is not). The boxes are given explicitly because the reference's head sits on a bright wall and
the film's on a bright painted wall - a colour mask would include the wall in both.

Reported on the head box only:
  L p05/p50/p95, distinct levels >= 2 % (the painted-value count a viewer perceives)
  the eye band's bright share (> 1.55 x the head's median) and dark share (< 0.62 x)
  the jaw band's mean against the cheek band's mean (a jaw that is lit = no jaw)
"""
import sys

import numpy as np
from PIL import Image


def head(p, x0, y0, x1, y1, label):
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)[y0:y1, x0:x1]
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    # exclude hair: keep rows below the hairline for the value stats, but report the cap too
    h, w = lum.shape
    v = lum.ravel()
    med = np.median(v)
    hist = np.bincount(np.round(v).astype(int).clip(0, 255), minlength=256) / v.size
    print("%-10s %dx%d px  L p05 %5.1f p50 %5.1f p95 %5.1f  levels(>=2%%) %2d"
          % (label, w, h, np.percentile(v, 5), med, np.percentile(v, 95),
             int((hist >= 0.02).sum())))
    # eye band = 28-40 % of the head height
    eb = lum[int(0.28 * h):int(0.40 * h)].ravel()
    print("           eye band: bright(>1.55x) %5.2f %%  dark(<0.62x) %5.2f %%  L p05 %5.1f p95 %5.1f"
          % (100 * (eb > 1.55 * med).mean(), 100 * (eb < 0.62 * med).mean(),
             np.percentile(eb, 5), np.percentile(eb, 95)))
    cheek = lum[int(0.46 * h):int(0.62 * h), int(0.52 * w):int(0.92 * w)].mean()
    jaw = lum[int(0.80 * h):int(0.95 * h), int(0.25 * w):int(0.75 * w)].mean()
    fore = lum[int(0.10 * h):int(0.24 * h), int(0.30 * w):int(0.70 * w)].mean()
    print("           forehead %5.1f  cheek %5.1f  jaw %5.1f   (jaw - cheek) %+5.1f  (fore - cheek) %+5.1f"
          % (fore, cheek, jaw, jaw - cheek, fore - cheek))


if __name__ == "__main__":
    head("/workspace/work/2026-12-06-gta-sa-refs/ref/frames/09-face-3q-closeup.png",
         468, 128, 660, 300, "ref-09")
    head("/workspace/work/2026-12-07-cast-v2-audit/mf/m360.png", 336, 497, 428, 585, "film-360")
    head("/workspace/work/2026-12-07-cast-v2-audit/mf/m539.png", 492, 505, 570, 583, "film-539")
