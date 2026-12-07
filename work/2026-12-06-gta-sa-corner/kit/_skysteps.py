"""_skysteps.py - does the shipped sky-step gate reproduce the reference's own numbers?

G-SKY says "the sky is a gradient: no adjacent step above 12/255 across the top 40 %".  The
shipped `metrics.sky_steps` averages **all** pixels in each of five horizontal slices of the top
40 %, sky or not.  On the reference corpus that is wrong by construction: frame 07 (alley) and
frame 12 (dawn) measure 48.7 and 23.0 because the slices contain a lit wall and a roofline, and
frame 03 measures 2.9 only because its horizon happens to sit at 0.61.

A gate that scores a wall as sky cannot tell a banded sky from a low roofline.  This compares
the shipped reading against the same five slices restricted to sky-mask pixels, on both corpora.
"""
import glob
import sys

import numpy as np
from PIL import Image

W = 960
REF = "/workspace/work/2026-12-06-gta-sa-refs/ref/frames/*.png"


def load(p, w=W):
    im = Image.open(p).convert("RGB")
    h = max(1, round(im.height * w / im.width))
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255.0


def grey(rgb):
    return rgb @ np.array([0.299, 0.587, 0.114], np.float32)


def sky_mask(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (b > r + 0.02) & (grey(rgb) > 0.35)


def steps(rgb, sky_only):
    g = grey(rgb)
    m = sky_mask(rgb)
    h = g.shape[0]
    top = int(h * 0.40)
    edges = np.linspace(0, top, 6).astype(int)
    v = []
    for i in range(5):
        a, b = edges[i], edges[i + 1]
        if sky_only:
            sel = m[a:b]
            if sel.mean() < 0.05:
                v.append(np.nan)
                continue
            v.append(255 * g[a:b][sel].mean())
        else:
            v.append(255 * g[a:b].mean())
    v = np.array(v, float)
    if np.isnan(v).all():
        return float("nan"), [None] * 5
    # a slice with no sky says nothing; compare only the contiguous run that has sky
    ok = ~np.isnan(v)
    if ok.sum() < 2:
        return 0.0, [None if x != x else round(x, 1) for x in v]
    w = np.where(ok)[0]
    d = np.abs(np.diff(v[w]))
    return float(d.max()) if len(d) else 0.0, [None if x != x else round(x, 1) for x in v]


def main():
    paths = sys.argv[1:] or sorted(glob.glob(REF))
    print("%-34s %8s %8s   %s" % ("frame", "all", "sky-only", "slices (sky-only)"))
    for p in paths:
        rgb = load(p)
        a, _ = steps(rgb, False)
        b, sl = steps(rgb, True)
        print("%-34s %8.1f %8.1f   %s" % (p.split("/")[-1], a, b, sl))


if __name__ == "__main__":
    main()
