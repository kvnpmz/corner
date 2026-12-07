"""palette.py - measure the film's named regions against the reference's, and report ΔE.

The gate is region-based, not a list of eleven fixed tones: the reference has no canonical
eleven, so a "palette gate" that hard-codes them is measuring our own earlier render.  What the
reference does support is a statement like "asphalt is #46423C-ish and warm, foliage is a
desaturated olive, skin has no specular" - so each named region is sampled in both and compared.

usage:
    python3 kit/palette.py FRAME [FRAME...]        # per-frame regions + ΔE to the reference
    python3 kit/palette.py --ref                   # what the reference regions measure
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
REFDIR = "/workspace/work/2026-12-06-gta-sa-refs/ref/frames"

# The reference's own values, sampled by hand from the 12 curated frames and recorded in
# work/2026-12-06-gta-sa-refs/REFERENCE.md section 3.  These are the ONLY palette numbers the
# gates use, and every one is traceable to a frame.
REF = {
    "sky_day_top":   ("#4FAAF6", "03-street-dialogue-day, top of frame"),
    "sky_dusk":      ("#5690C2", "05-street-wide-dusk, top of frame"),
    "asphalt":       ("#46423C", "05-street-wide-dusk, road at 20 m"),
    "stucco_lit":    ("#DFC29B", "05-street-wide-dusk, sunlit shopfront"),
    "foliage":       ("#4E6A33", "03-street-dialogue-day, palm frond"),
    "skin_mid":      ("#9C6642", "09-face-3q-closeup, cheek in key light"),
    "denim":         ("#3F5675", "09-face-3q-closeup, jeans"),
}

# What the reference measures for its own foliage, under the SAME code that measures the film:
# the median of the green-dominant pixels, over the 9 curated frames that contain any foliage.
# The hand-sampled #4E6A33 above is a *lit frond*, and the median is a whole canopy, which is
# necessarily darker.  Gating against the lit-frond value fails the reference on its own frames
# (ΔE 26-36), and a gate that fails its own reference is measuring the wrong thing.  So foliage
# is compared against this measured value and the hand sample is kept above as the design
# target, with the difference stated rather than hidden.
REF_MEASURED = {
    "foliage": ("#344730", "median of green-dominant pixels, 9 reference frames, this code"),
}

C = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float64)


def lab(rgb):
    """CIE L*a*b* from sRGB 0-255, D65.  ΔE here is CIE76, which is honest enough for a
    palette check and is what the gate quotes."""
    v = np.asarray(rgb, np.float64) / 255.0
    v = np.where(v > 0.04045, ((v + 0.055) / 1.055) ** 2.4, v / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805],
                  [0.2126, 0.7152, 0.0722],
                  [0.0193, 0.1192, 0.9505]])
    xyz = v @ M.T
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[1] - 16
    a = 500 * (f[0] - f[1])
    b = 200 * (f[1] - f[2])
    return np.array([L, a, b])


def dE(rgb1, rgb2):
    return float(np.linalg.norm(lab(rgb1) - lab(rgb2)))


def hexs(rgb):
    return "#%02X%02X%02X" % tuple(int(round(c)) for c in rgb)


def region(img, y0, y1, x0, x1):
    a = np.asarray(img, np.float64)
    h, w = a.shape[:2]
    return a[int(h * y0):int(h * y1), int(w * x0):int(w * x1)].reshape(-1, 3).mean(0)


def foliage_mean(img, box):
    """The median of the pixels that read as foliage: green the dominant channel, yellow-green
    rather than blue-green, and brighter than the set's darks.

    Two corrections, both measured.  A "most saturated" percentile is the wrong measure -
    relative saturation peaks in near-black green and reported the palm's shadowed underside.
    And a fixed box is the wrong region: at (0.10-0.40) of a 9:16 frame it is mostly *sky*, so
    the measure returned #7F9DAF and #63B2F0 - the sky colour - and scored the foliage at ΔE 48
    and 73.  A surface measure has to find the surface.  The mask below is the whole frame, and
    it requires g to beat both r and b by 6, which excludes the sky (b dominant), the stucco
    (r dominant) and the road (all three near equal)."""
    a = np.asarray(img, np.float64)
    h, w = a.shape[:2]
    if box is None:
        z = a.reshape(-1, 3)
    else:
        z = a[int(h * box[0]):int(h * box[1]), int(w * box[2]):int(w * box[3])].reshape(-1, 3)
    g = z[:, 1]
    m = (g > z[:, 0] + 6) & (g > z[:, 2] + 6) & (g > 40) & (g < 190)
    if m.sum() < 30:
        return None
    return np.median(z[m], axis=0)


def sky_mean(img, y0=0.0, y1=0.20):
    """The sky's colour in a band of the frame, over sky pixels only.

    A fixed box that averages whatever is in it reports an awning as #5E6E7C and scores the sky
    at ΔE 42.  Same correction as foliage: find the surface, do not assume a box contains it."""
    a = np.asarray(img, np.float64)
    h, w = a.shape[:2]
    z = a[int(h * y0):int(h * y1)].reshape(-1, 3)
    r, g, b = z[:, 0], z[:, 1], z[:, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    m = (b > r + 8) & (lum > 90) & (b > 140)
    if m.sum() < 200:
        return None
    return np.median(z[m], axis=0)


def asphalt_mean(img):
    """The road: dark, neutral, and not a shadow or a green.

    The reference's daylight road is (70, 66, 60) and its shade road (33, 27, 24) — dark and
    almost unsaturated.  Pavement is (180, 180, 172) and a wall is warm and bright, so a mask at
    grey 35-125 with saturation under 0.14 finds the road and nothing else."""
    a = np.asarray(img, np.float64).reshape(-1, 3)
    r, g, b = a[:, 0], a[:, 1], a[:, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx = a.max(axis=1)
    mn = a.min(axis=1)
    sat = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    m = (lum > 35) & (lum < 128) & (sat < 0.14) & (b <= g + 6)
    if m.sum() < 500:
        return None
    return np.median(a[m], axis=0)


def target(region):
    """The reference value a named region is scored against.  Foliage uses the measured canopy
    median (REF_MEASURED), everything else the hand-sampled design value (REF).  One function so
    the two scripts that gate cannot disagree about which number is in force."""
    if region in REF_MEASURED:
        return REF_MEASURED[region][0]
    return REF[region][0]


def dE_to(region, rgb):
    """ΔE of a measured region colour from its reference.  None in, None out."""
    if rgb is None:
        return None
    return dE(rgb, C(target(region)))


def measure(src):
    """`src` is a path or an already-open PIL image.  A region with no such surface in it
    returns None and is skipped by the gate, rather than being scored against a colour it is
    not: a frame with no palm in it has no foliage to be wrong about, and a frame whose bottom
    is pavement has no asphalt to be wrong about."""
    img = (src if hasattr(src, "load") else Image.open(src)).convert("RGB")
    out = {
        "sky_top": sky_mean(img, 0.00, 0.22),
        "sky_horizon": sky_mean(img, 0.30, 0.50),
        "asphalt": asphalt_mean(img),
        "foliage": foliage_mean(img, None),
        "stucco": stucco_mean(img),
    }
    return out


def stucco_mean(img):
    """The sunlit wall: warm, bright, and red-dominant.  Same reasoning as foliage - find the
    surface, do not assume a box contains it."""
    a = np.asarray(img, np.float64).reshape(-1, 3)
    r, g, b = a[:, 0], a[:, 1], a[:, 2]
    m = (r > g + 12) & (g > b + 8) & (r > 150) & (r < 245)
    if m.sum() < 200:
        return None
    return np.median(a[m], axis=0)


def main():
    if "--ref" in sys.argv:
        print(json.dumps({k: {"hex": v[0], "source": v[1]} for k, v in REF.items()}, indent=1))
        return 0
    paths = [p for p in sys.argv[1:] if not p.startswith("-")]
    rows = []
    for p in paths:
        m = measure(p)
        print("\n" + os.path.basename(p))
        checks = [("sky_top", m["sky_top"], "sky_day_top"), ("asphalt", m["asphalt"], "asphalt"),
                  ("foliage", m["foliage"], "foliage")]
        for name, rgb, key in checks:
            if rgb is None:
                print("  %-9s (not in frame)" % name)
                continue
            print("  %-9s %s   ref %s  dE %5.1f" % (name, hexs(rgb), target(key),
                                                   dE(rgb, C(target(key)))))
            rows.append((os.path.basename(p), name, hexs(rgb), target(key),
                         dE(rgb, C(target(key)))))
    # the gate the acceptance table names: every named region within dE 12
    worst = max(r[4] for r in rows) if rows else 999
    fails = [r for r in rows if r[4] > 12]
    print("\nG-PAL: worst region dE %.1f of 12 allowed, %d region(s) out of tolerance"
          % (worst, len(fails)))
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
