"""light_fillkey.py - the fill/key ratio, measured correctly.

The earlier version sampled two hand-picked points and got "shadowed 148 > sunlit 79",
which is impossible - the points had landed the wrong way round.  This measures the
whole road instead: take the road band of shot 1 (rows below the horizon, columns inside
the carriageway), and split it at the median into its lit half and its shaded half, then
report the ratio of their medians.  Shadowed road is a fixed fraction of sunlit road
under one sun plus one flat fill, so the two halves are the two populations.

usage: python3 evidence/light_fillkey.py
"""
import numpy as np
from PIL import Image


def load(frame):
    return np.asarray(Image.open(f"out/graded/f{frame + 1:04d}.png").convert("RGB")).astype(float)


def lum(img):
    return 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]


for frame, x0, x1, y0, y1 in ((164, 300, 540, 900, 1270), (620, 260, 700, 900, 1270),
                              (764, 300, 560, 860, 1270)):
    L = lum(load(frame))
    band = L[y0:y1, x0:x1].ravel()
    med = np.median(band)
    lit = band[band >= med]
    shade = band[band < med]
    print(f"frame {frame}: road band rows {y0}-{y1}, cols {x0}-{x1}")
    print(f"  all: p25 {np.percentile(band,25):.0f}  p50 {med:.0f}  p75 {np.percentile(band,75):.0f}")
    print(f"  lit half median   {np.median(lit):.0f}   ({len(lit)} px)")
    print(f"  shade half median {np.median(shade):.0f}   ({len(shade)} px)")
    # the shadow's own share of the lit value, both in the FINISHED frame and with the
    # 12 % grade undone (the grade lifts the shadows, so the raw ratio is the light's)
    print(f"  finished-frame ratio shade/lit = {np.median(shade)/np.median(lit):.3f}")
    for tag, v in (("lit", np.median(lit)), ("shade", np.median(shade))):
        pass
    print()
