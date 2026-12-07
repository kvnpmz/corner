"""face_delivered2.py - the delivered face measured INSIDE the head, with a mask.

Earlier boxes included the wall behind the head and the vest at the collar, which pushed p95 to
250 and made "range" meaningless. This builds a mask from the head's own pixels (warm, and
between the hair above and the collar below) and measures only inside it.
"""
import numpy as np
from PIL import Image


def run(p, box, label, hair_frac=0.20):
    a = np.asarray(Image.open(p).convert("RGB").crop(box)).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    h, w = lum.shape
    # skin: warm and mid-toned; excludes hair (very dark) and wall (bright, high-chroma warm)
    skin = (r > g) & (g > b) & (r - b >= 16) & (lum > 40) & (lum < 0.86 * np.percentile(lum, 98))
    skin[: int(hair_frac * h)] = False
    if skin.sum() < 50:
        print("  %-12s no skin in box" % label)
        return
    v = lum[skin]
    p05, p50, p95 = np.percentile(v, 5), np.median(v), np.percentile(v, 95)
    # vertical split inside the mask
    ys, xs = np.nonzero(skin)
    mid = w // 2
    L = lum[skin & (np.arange(w)[None, :] < mid)].mean()
    R = lum[skin & (np.arange(w)[None, :] >= mid)].mean()
    T = lum[skin & (np.arange(h)[:, None] < h // 2)].mean()
    B = lum[skin & (np.arange(h)[:, None] >= h // 2)].mean()
    print("  %-12s skin px %5d  L p05 %5.1f p50 %5.1f p95 %5.1f  range %5.1f  "
          "across %+5.1f  down %+5.1f" % (label, int(skin.sum()), p05, p50, p95, p95 - p05, L - R, T - B))


print("delivered face, measured inside a skin mask (no wall, no vest, no hair):")
run("/workspace/work/2026-12-07-cast-v2-audit/ref_shot01.png", (200, 150, 500, 450), "refstyle01")
run("/workspace/work/2026-12-07-cast-v2-audit/mf/m360.png", (334, 496, 430, 592), "film360")
run("/workspace/work/2026-12-07-cast-v2-audit/mf/m539.png", (490, 505, 574, 590), "film539")
