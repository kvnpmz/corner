#!/usr/bin/env python3
"""Numeric picture diagnostics (no reference frames written to disk).

For each sample prints a coarse grid of luminance and gradient energy for the
generated still and the reference frame, so structural differences can be
read off numbers instead of copied images.

Usage: python tmp/t89/grid.py <manifest> <shot>
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))
import picture_gate as pg  # noqa: E402

PROJ = ROOT / "tmp" / "t82" / "proj"


def cells(im, ny=6, nx=6):
    g = pg.gradient(im)
    lum = im.astype(np.float64).mean(axis=2)
    h, w = g.shape
    ys = np.linspace(0, h, ny + 1).astype(int)
    xs = np.linspace(0, w, nx + 1).astype(int)
    eg = np.zeros((ny, nx))
    lm = np.zeros((ny, nx))
    for i in range(ny):
        for j in range(nx):
            eg[i, j] = g[ys[i]:ys[i + 1], xs[j]:xs[j + 1]].mean()
            lm[i, j] = lum[ys[i]:ys[i + 1], xs[j]:xs[j + 1]].mean()
    return eg, lm


def show(name, im):
    eg, lm = cells(im)
    eg = eg / max(1e-9, eg.max())
    print("  %s edge grid (normalised, row=top..bottom)" % name)
    for row in eg:
        print("   " + " ".join("%4.2f" % v for v in row))
    print("  %s lum grid" % name)
    for row in lm:
        print("   " + " ".join("%4.0f" % v for v in row))
    print("  %s lum p10/50/90 = %.0f/%.0f/%.0f  gmean=%.2f gmax=%.1f"
          % (name, np.percentile(lm, 10), np.percentile(lm, 50),
             np.percentile(lm, 90), pg.gradient(im).mean(),
             pg.gradient(im).max()))


def main():
    manifest = Path(sys.argv[1]).resolve()
    sid = sys.argv[2]
    samples = [s for s in __import__("json").loads(manifest.read_text())["samples"]
               if s["shot"] == sid]
    ref = pg.reference_video(PROJ)
    print("REF", sid)
    for s in samples:
        r = pg.ref_frame(ref, float(s["ref_t"]))
        print(" t=%s" % s["ref_t"])
        show("ref", r)
        break
    for s in samples:
        im = pg.load_bgr(s["still"])
        print("GEN %s t=%s" % (s["tag"], s["ref_t"]))
        show("gen", im)


if __name__ == "__main__":
    main()
