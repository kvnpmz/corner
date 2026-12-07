"""samesize.py - both faces reduced to the head size the FILM delivers, then compared.

This is the only fair comparison available. The reference close-up gives the head 165 px; the
film gives ours 40 px in shot 1 and 72 px in shot 2. Comparing a 183 px preview with a 165 px
reference asks "does our face have as much detail as theirs at a size neither is shown at".

So: crop each head, LANCZOS down to the target head height, and measure the same statistics on
both - value levels, eye-band bright/dark share, and the luma histogram's shape.

usage: python3 samesize.py TARGET_HEAD_PX
"""
import sys

import numpy as np
from PIL import Image

REF = ("/workspace/work/2026-12-06-gta-sa-refs/ref/frames/09-face-3q-closeup.png",
       470, 122, 660, 300)          # head box in the reference close-up (crown..jaw)
OURS = ("/workspace/work/2026-12-06-gta-sa-corner/stills/q_face.png",
        168, 140, 330, 330)          # head box in the newest face still


def stats(a, label):
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    v = lum.ravel()
    med = np.median(v)
    hist = np.bincount(np.round(v).astype(int).clip(0, 255), minlength=256) / v.size
    h = lum.shape[0]
    eb = lum[int(0.30 * h):int(0.46 * h)].ravel()
    print("  %-8s L p05 %5.1f p50 %5.1f p95 %5.1f  levels(>=2%%) %2d  eye-band br %5.1f %% dk %5.1f %%"
          % (label, np.percentile(v, 5), med, np.percentile(v, 95),
             int((hist >= 0.02).sum()), 100 * (eb > 1.55 * med).mean(),
             100 * (eb < 0.62 * med).mean()))


def main():
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 72
    print("head height %d px (what the film gives the head in shot 2)" % target)
    for (p, x0, y0, x1, y1), nm in ((REF, "ref"), (OURS, "ours")):
        im = Image.open(p).convert("RGB").crop((x0, y0, x1, y1))
        s = target / float(im.height)
        im2 = im.resize((max(1, int(im.width * s)), target), Image.LANCZOS)
        stats(np.asarray(im2).astype(np.float32), nm)
    print("\nand at %d px (shot 1)" % 40)
    target = 40
    for (p, x0, y0, x1, y1), nm in ((REF, "ref"), (OURS, "ours")):
        im = Image.open(p).convert("RGB").crop((x0, y0, x1, y1))
        s = target / float(im.height)
        im2 = im.resize((max(1, int(im.width * s)), target), Image.LANCZOS)
        stats(np.asarray(im2).astype(np.float32), nm)


if __name__ == "__main__":
    main()
