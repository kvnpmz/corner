"""refstyle_measure.py - the ps2_refstyle target, measured the same way as our cast.

Three comparisons, all against the same instruments already applied to ours:

  1. the FACE in ref shot 01 (frontal, big) vs our q_face still
  2. the FIGURE at distance in ref shot 03 (the crowd, ~60-90 px tall) vs our film frame 360
  3. how many distinct figures are in shot 03 and how big they are - i.e. what a crowd target
     actually asks of a cast, which is the number that decides whether face detail or body
     proportion is the budget.

Head boxes are hand-picked from the pictures and printed, so they can be checked.
"""
import numpy as np
from PIL import Image

def stats(p, box, label):
    a = np.asarray(Image.open(p).convert("RGB").crop(box)).astype(np.float32)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    v = lum.ravel()
    med = np.median(v)
    hist = np.bincount(np.round(v).astype(int).clip(0, 255), minlength=256) / v.size
    h = lum.shape[0]
    eb = lum[int(0.30 * h):int(0.46 * h)].ravel()
    print("  %-14s %3dx%-3d  L p05 %5.1f p50 %5.1f p95 %5.1f  levels(>=2%%) %2d  "
          "eye-band br %5.1f%% dk %5.1f%%" %
          (label, a.shape[1], h, np.percentile(v, 5), med, np.percentile(v, 95),
           int((hist >= 0.02).sum()), 100 * (eb > 1.55 * med).mean(),
           100 * (eb < 0.62 * med).mean()))

OUT = "/workspace/work/2026-12-07-cast-v2-audit/"
print("A. FACE at close range")
stats(OUT + "ref_shot01.png", (196, 150, 500, 460), "refstyle01")
stats("/workspace/work/2026-12-06-gta-sa-corner/stills/q_face.png", (166, 138, 334, 302), "ours")

print()
print("B. whole-frame values (skin/hair/garment mix)")
for p, lbl in ((OUT + "ref_shot01.png", "refstyle01"),
               (OUT + "ref_shot02.png", "refstyle02"),
               (OUT + "ref_shot03.png", "refstyle03"),):
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    mx = a.max(axis=2); mn = a.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    print("  %-12s %dx%d  sat %.3f  L p50 %5.1f  dark-share(<0.5 p50) %.3f" %
          (lbl, a.shape[1], a.shape[0], sat.mean(), np.median(lum),
           (lum < 0.5 * np.median(lum)).mean()))
