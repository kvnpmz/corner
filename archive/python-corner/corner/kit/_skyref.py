"""_skyref.py - what the reference sky actually does, band by band.

The gate says "sky is a gradient, never bands".  To build one that matches the reference, the
gradient has to be measured rather than invented: this prints, for each authentic frame, the
sky-mask share of each 5 % row band, the mean colour of the sky pixels in it, and the luminance
trend from the top of frame down to the horizon.
"""
import glob
import sys

import numpy as np
from PIL import Image

if __package__:
    from .palette import REF_GLOB
else:
    from palette import REF_GLOB

W = 960


def load(p, w=W):
    im = Image.open(p).convert("RGB")
    h = max(1, round(im.height * w / im.width))
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255.0


def grey(rgb):
    return rgb @ np.array([0.299, 0.587, 0.114], np.float32)


def sky_mask(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (b > r + 0.02) & (grey(rgb) > 0.35)


for p in sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else REF_GLOB)):
    rgb = load(p)
    m = sky_mask(rgb)
    h = rgb.shape[0]
    print("\n==", p.split("/")[-1])
    for i in range(20):
        a, b = int(h * i / 20), int(h * (i + 1) / 20)
        mm = m[a:b]
        if mm.mean() < 0.15:
            print("  %3d%%  sky %4.0f%%" % (i * 5, 100 * mm.mean()))
            continue
        z = rgb[a:b][mm]
        print("  %3d%%  sky %4.0f%%  #%02X%02X%02X  lum %5.1f  sat %.2f" % (
            i * 5, 100 * mm.mean(), *(int(round(c * 255)) for c in z.mean(0)),
            255 * grey(z.reshape(-1, 3)).mean(),
            float(((z.max(1) - z.min(1)) / np.maximum(z.max(1), 1e-6)).mean())))
