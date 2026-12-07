"""softness.py - is the difference geometry or paint? Measured as EDGE ANGLE, not gradient.

The eye is unreliable about "smooth": a low-poly face lit by one sun shades PER-FACE, so it shows
few values but with wide steps at the facet edges. A high-poly face shows a continuous ramp.

So: over the skin mask, take horizontal scans within each row, compute |dL/dx|, and report
  step_share   share of pixels where the local |dL/dx| exceeds 6/255 (a visible facet edge)
  edge_width   median run length of a continuous gradient (px) - 1 px means "facet, not ramp"

A face whose facets are big shows FEW distinct values and MANY edges. A soft-shaded face shows a
continuous ramp: MANY distinct values and FEW hard edges. That distinction separates "flat bands"
from "smooth modelling" in a way a histogram cannot.
"""
import numpy as np
from PIL import Image


def run(path, box, label):
    a = np.asarray(Image.open(path).convert("RGB").crop(box)).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    skin = (r > g) & (g > b) & (r - b >= 14) & (lum > 35) & (lum < 245)
    h, w = lum.shape
    diffs = []
    for y in range(1, h - 1):
        m = skin[y, 1:-1] & skin[y, :-2] & skin[y, 2:]
        if m.sum() < 12:
            continue
        d = np.abs(lum[y, 2:] - lum[y, :-2])[m]
        diffs.append(d)
    if not diffs:
        print("%-11s no scans" % label)
        return
    d = np.concatenate(diffs)
    step = float((d > 6.0).mean())
    # typical magnitude of a change, and how often it is ZERO (a flat plane spanning pixels)
    zero = float((d < 1.0).mean())
    print("%-11s |dL/dx| median %5.1f/255  p95 %5.1f/255  step_share(>6) %.3f  "
          "flat_share(<1) %.3f" % (label, np.median(d), np.percentile(d, 95), step, zero))


R5 = "/workspace/work/2026-12-07-cast-v2-audit/r5/"
print("target (ps2_refstyle5):")
run(R5 + "h40.png", (471, 121, 905, 470), "girl h40")
run(R5 + "h14.png", (250, 30, 700, 470), "girl h14")
run(R5 + "h5.png", (600, 40, 830, 270), "blonde h5")
print()
print("ours (decoded master):")
run("/workspace/work/2026-12-07-cast-v2-audit/mf2/m360.png", (334, 496, 430, 592), "ours 360")
run("/workspace/work/2026-12-07-cast-v2-audit/mf2/m539.png", (490, 505, 574, 590), "ours 539")
print()
print("ours (preview, flat-shaded, for reference only):")
run("/workspace/work/2026-12-06-gta-sa-corner/stills/q_face.png", (166, 138, 334, 302), "ours prev")
