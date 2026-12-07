"""ramp_check.py - is the plan's R5 target actually reachable? A feasibility check, not a claim.

R5 asks the rebuilt face to reach edge strength <= 22/255 and step_share >= 0.13 on a decoded
frame. Before a fresh session commits to that, it is worth knowing what the CURRENT cast would
measure if only its paint were softened -- otherwise the target may be unreachable and the
session wastes a pass chasing it.

Method: take the atlas, apply a small box blur to the face region (a crude stand-in for
"widen the paint's transitions"), re-render the preview, and measure edge strength on it.
The preview is flat-shaded so its ABSOLUTE numbers do not transfer to the film; what transfers
is whether softening the paint moves the EDGE PROFILE in the right direction and by how much.
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
import cast as C

fig = C.Figure(name="carl", height=1.82, build="average", skin="dark",
               shirt="#C8C4B8", trousers="#38495E", hair="#1E1611", shoe="#241F1A", seed=3)
atl = fig.atlas()
x0, y0, x1, y1 = (int(round(v * 256)) for v in C.REG["face"])


def blur(a, k):
    if k <= 1:
        return a
    out = a.copy()
    pad = k // 2
    hh, ww = y1 - y0, x1 - x0
    p = np.pad(a[y0:y1, x0:x1], ((pad, pad), (pad, pad), (0, 0)), mode="edge")
    acc = np.zeros((hh, ww, 3), np.float32)
    for dy in range(k):
        for dx in range(k):
            acc += p[dy:dy + hh, dx:dx + ww]
    out[y0:y1, x0:x1] = acc / (k * k)
    return out


def edge_stats(img):
    f = img[y0:y1, x0:x1]
    lum = 0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]
    d = np.abs(np.diff(lum, axis=1)).ravel()
    return np.percentile(d, 95) * 255, float((d * 255 > 6).mean())


for k in (1, 2, 3, 5):
    p95, share = edge_stats(blur(atl, k))
    Image.fromarray((np.clip(blur(atl, k), 0, 1) * 255).astype(np.uint8)).save(
        "/workspace/work/2026-12-07-cast-v2-audit/atlas_blur%d.png" % k)
    print("atlas face blur k=%d: edge p95 %5.1f/255  step_share %.3f" % (k, p95, share))
