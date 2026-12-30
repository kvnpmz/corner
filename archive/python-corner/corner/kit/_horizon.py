"""_horizon.py - find a horizon measure that works in both corpora, or prove none does.

`metrics.horizon_row` asks for the lowest row where *more than half of the full frame width* is
sky.  That reading is fine on the reference frames, which are 2.49:1 widescreen: the buildings
sit in the outer thirds and the middle is open sky, giving 0.500-0.611 on the three street
shots.  In a 9:16 frame the horizontal field is a third as wide relative to the vertical, so the
same street fills the frame edge to edge and the full-width sky share never reaches 0.5 below
the roofline - it stops at 0.364 on a shot whose horizon is 0.44 by construction.

That is a measuring error, not a composition error: the frame does show sky down the street to
a horizon at 0.44, but the metric is voting with columns that are wall.  So this compares
candidate definitions on both corpora, and prints the reference's own numbers against each,
because a gate that cannot reproduce the reference's values is not measuring the thing it names.

  full    the shipped metric: lowest row with >50 % of all columns sky
  band    the same, restricted to the central 40 % of columns (the street's own sky)
  skyline per-column skyline, median over columns that see sky at all

usage: python3 kit/_horizon.py [FRAME...]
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


def row_share(m, x0=0.0, x1=1.0):
    h, w = m.shape
    sub = m[:, int(w * x0):int(w * x1)]
    rows = sub.mean(axis=1)
    below = np.where(rows < 0.5)[0]
    below = below[below > h * 0.05]
    return float(below[0] / h) if len(below) else 1.0


def skyline(m):
    """Median row at which a sky-bearing column stops being sky, counting only the run from
    the top of frame: the sky is continuous from the top down to the skyline, and anything
    below is a gap between buildings."""
    h, w = m.shape
    rows = []
    for c in range(w):
        col = m[:, c]
        if col.mean() < 0.05:
            continue
        nz = np.where(col)[0]
        end = nz[0]
        for y in nz:
            if y <= end + 1:
                end = y
            else:
                break
        rows.append(end / h)
    return float(np.median(rows)) if rows else 1.0


def main():
    paths = sys.argv[1:] or sorted(glob.glob(REF_GLOB))
    print("%-34s %6s %6s %6s %7s" % ("frame", "full", "band", "skyline", "sky%"))
    for p in paths:
        rgb = load(p)
        m = sky_mask(rgb)
        print("%-34s %6.3f %6.3f %6.3f %7.1f"
              % (p.split("/")[-1], row_share(m), row_share(m, 0.30, 0.70),
                 skyline(m), 100 * m.mean()))


if __name__ == "__main__":
    main()
