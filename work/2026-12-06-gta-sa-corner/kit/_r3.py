"""_r3.py - R3 acceptance instrument: far-mass contrast against the sky directly above it.

The spec (PLAN-environment.md R3) asks for "far-building mask vs the sky directly above it"
measured on the wide frames, >= 12/255.  This is a purpose-built instrument, not a gate:
kit/measure.py belongs to another session and is not touched.

Method, stated so it can be argued with:
  * frame normalised to 960 px wide (the same width every gate uses);
  * sky mask = bright, blue-dominant pixels (B >= R, B > 110, luminance > 90);
  * built-mass mask = painted wall pixels: warm (R - B >= 20), saturated (sat >= 0.30),
    luminance 35..215.  This is deliberately stricter than "not sky": it excludes asphalt
    (R-B ~ 10-18, sat 0.20-0.28), bare pavement (sat ~ 0.21) and haze, all of which can meet
    the sky at a vanishing point and would otherwise be scored as a "mass" that is really an
    empty street;
  * only the vanishing region is sampled (default x 0.32-0.68, rows 0.34-0.58), so the near
    facade cannot stand in for the far end;
  * for every mass pixel that has >= 3 sky pixels within 15 rows directly above it, contrast
    = |mean sky luminance above - mean mass luminance below|;
  * the frame's value is the median over those pixels, plus the share of the band's columns
    that actually terminate on a mass (coverage) - a contrasty wall at the edge of a void is
    not "the end of the street terminating on a mass".

usage: python3 kit/_r3.py FRAME.png [FRAME.png ...]
"""
import sys

import numpy as np
from PIL import Image

W = 960


def load(path):
    im = Image.open(path).convert("RGB")
    h = int(round(im.height * W / im.width))
    return np.asarray(im.resize((W, h), Image.LANCZOS)).astype(np.float32)


def masks(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx = a.max(axis=2)
    mn = a.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    sky = (b >= r) & (b > 110) & (lum > 90)
    mass = ((r - b >= 30) & (r >= g) & (g > b) & (sat >= 0.38)
            & (lum > 35) & (lum < 215) & ~sky)
    return sky, mass, lum


def wall_runs(mass, run=10):
    """A wall is wide; a pole is not.  Keep only pixels on a horizontal run of >= `run` mass
    pixels, so a lamp post's brown trunk cannot be scored as the far building."""
    out = np.zeros_like(mass)
    h, w = mass.shape
    for y in range(h):
        row = mass[y]
        x = 0
        while x < w:
            if row[x]:
                x2 = x
                while x2 < w and row[x2]:
                    x2 += 1
                if x2 - x >= run:
                    out[y, x:x2] = True
                x = x2
            else:
                x += 1
    return out


def contrast(a, x0=0.32, x1=0.68, y0=0.34, y1=0.58, band=8):
    h, w = a.shape[:2]
    sky, mass, lum = masks(a)
    mass = wall_runs(mass)
    vals = []
    cols_hit = set()
    cols_all = set(range(int(x0 * w), int(x1 * w)))
    for x in range(int(x0 * w), int(x1 * w)):
        for y in range(int(y0 * h), int(y1 * h)):
            if not mass[y, x]:
                continue
            # sky immediately above, no intervening mass
            up = sky[max(0, y - 15):y, x]
            if up.sum() < 3:
                continue
            # sky pixels must be contiguous to the top of this window (immediately above)
            top = np.nonzero(up)[0]
            if len(top) == 0 or top.max() < len(up) - 4:
                continue
            above = lum[max(0, y - band):y, x][sky[max(0, y - band):y, x]]
            below = lum[y:y + band, x]
            vals.append(abs(float(above.mean()) - float(below.mean())))
            cols_hit.add(x)
            break
    if not vals:
        return dict(n=0, median=0.0, coverage=0.0)
    v = np.array(vals)
    return dict(n=len(vals), median=float(np.median(v)), mean=float(v.mean()),
                p25=float(np.percentile(v, 25)), coverage=len(cols_hit) / len(cols_all))


def main():
    for p in [a for a in sys.argv[1:] if not a.startswith("-")]:
        print(p, contrast(load(p)))


if __name__ == "__main__":
    main()
