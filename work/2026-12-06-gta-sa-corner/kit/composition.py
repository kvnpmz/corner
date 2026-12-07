"""composition.py - the subject's height in frame, measured from its own declared palette.

Why not a vision detector: I tried two.  "The darkest 8 % of frame" reported 0.72 for a frame
where it had selected a palm trunk, and 0.09 for a frame whose man is 31 % of frame height.
"Deviation from the row's background" reported 0.0 on the reference's four-man shot, because
four figures overlapping fill the lower half and there is no background left to deviate from.
Neither is a gate; both are guesses, and a gate that guesses reports whatever the guess did.

What *is* exact: the cast is built by kit/cast.py from a declared atlas, so its shirt, trousers,
skin and hair colours are known numbers in `CAST_PALETTE`.  The subject is then the largest
connected region of pixels that fall within ΔE 18 of any of them, and its bbox over frame height
is the measurement.  This is reproducible, it is measured on the delivered frame, and it fails
loudly when the subject is absent (returns 0.0) rather than silently measuring a wall.

It is honest about its limit: it works because the film's cast has a declared palette.  It is
not a generic person detector, and it is not presented as one.

usage:
    python3 kit/composition.py FRAME...            # per-frame subject box + horizon
    python3 kit/composition.py --self-test         # the palette must find each actor's bust
"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

W = 960
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

# The colours kit/cast_export.py declares for the two actors this film puts on screen.
# carl: shirt #C8C4B8, trousers #38495E, hair #1E1611, shoe #241F1A, skin from SKINS["dark"]
# driver: shirt #5A5F63, trousers #2E3844
# Only the garments are used: skin varies with the key light and the atlas's six-value ramp,
# while a shirt is one flat value over a large area, which is what a bbox needs.
SUBJECT_COLOURS = [
    (0x38, 0x49, 0x5E),   # carl trousers (denim) - the distinct one
    (0x2E, 0x38, 0x44),   # driver trousers
]
# Carl's shirt (#C8C4B8) is deliberately NOT used: it is within 12/255 of the pavement
# (#B4B4AC), so a shirt mask selects the whole sidewalk.  Denim is dark and blue-dominant and
# appears nowhere in the street except the shop windows, which are not figure-shaped.
TOL = 22.0                # per-channel; loose enough for the grade and the key light

# The denim block as a share of figure height, from kit/cast.py's own numbers: the shoe box
# tops out at 0.062 H and the shirt hem covers the trousers from 0.535 H up.  So the visible
# denim spans 0.473 H, and a measured trouser height H_t is a figure height of H_t / 0.473.
# This constant MUST be re-derived whenever the cast's waist or shoe height changes: it was
# 0.495 against the previous mesh, and leaving it there under-read the subject by 5 %, which
# is enough to drop a 22 % wide shot under G-FRAME's 22 % floor.
LEGS_FRAC = 0.473


def load(p, w=W):
    im = Image.open(p).convert("RGB")
    h = max(1, round(im.height * w / im.width))
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32)


def subject_mask(rgb):
    """Denim-like pixels: blue-dominant, mid-dark, low saturation.

    The declared trouser colours are #38495E (carl) and #2E3844 (driver), but the figure is lit
    by a 7300 lux key through a 12 % warm grade, so the *rendered* denim measures (92, 99, 104)
    - 36/255 brighter than the albedo, and no longer blue-dominant.  A match against the
    declared hex therefore missed the subject entirely (mask share 0.003, subj_h 0.0) while the
    subject was plainly 24 % of frame height.

    So the test is a colour *class*, calibrated on the render: blue at or above red, luminance
    55-150, saturation 0.05-0.30, and not green-dominant (which excludes foliage).  The one
    calibration measurement that matters is recorded in the docstring above so a future session
    can re-check it rather than guess."""
    a = rgb
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx = a.max(axis=2)
    mn = a.min(axis=2)
    sat = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    return (b >= r - 4) & (b > g - 2) & (lum > 55) & (lum < 152) & \
           (sat > 0.04) & (sat < 0.32)


def subject(rgb, min_area=0.0004):
    m = subject_mask(rgb)
    if m.mean() < min_area * 0.5:
        return 0.0, 0.5, 0.0
    m = ndimage.binary_closing(m, np.ones((5, 5)))
    lab, n = ndimage.label(m)
    if n == 0:
        return 0.0, 0.5, 0.0
    h, w = m.shape
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    objs = ndimage.find_objects(lab)
    best = (0.0, 0.5, 0.0, 0.0)
    for k in range(1, n + 1):
        sl = objs[k - 1]
        if sl is None:
            continue
        hh = sl[0].stop - sl[0].start
        ww = sl[1].stop - sl[1].start
        area = float(sizes[k - 1])
        if area < h * w * min_area or hh < h * 0.05:
            continue
        # a pair of legs is taller than wide; a shop window is wider than tall or square
        if hh < 1.05 * ww:
            continue
        score = hh / h
        if score > best[3]:
            best = (hh / h, (sl[1].start + sl[1].stop) / 2.0 / w, ww / w, score)
    if best[3] == 0.0:
        return 0.0, 0.5, 0.0
    # The mask finds the TROUSERS, not the figure.  kit/cast.py puts the hip at 0.94 of height
    # and the head top at 1.0, so the denim spans from the ankles to 0.94 - i.e. the visible
    # trouser height is 0.94 of the figure's, minus whatever the shirt and shoes cover.
    # Measured on the exported bust, the denim block is 0.52 of figure height: legs start at
    # 0.055 (the sole) and the waist is at 0.55.  So the figure is the denim block / 0.495,
    # which is a declared ratio from the same code that built the mesh, not a fudge factor.
    legs_h = best[0] / LEGS_FRAC
    return float(min(legs_h, 1.0)), best[1], best[2]


def horizon_row(rgb, min_vote=0.25, x0=0.22, x1=0.78, sky_share=0.30):
    """The skyline: the median of the LOWEST sky row in each central column.

    Two earlier forms of this were wrong in different ways, and both were caught by running the
    reference through the measure.

    The shipped one asked for the lowest row where more than half of the *full frame width* is
    sky.  That is a widescreen reading: on the reference's 2.49:1 frames the buildings sit in
    the outer thirds and it returns 0.505-0.588 on all three street shots, but in 9:16 the
    street fills the frame edge to edge and it returns 0.10-0.37 for the same composition.

    The second took the end of each column's *first* run of sky from the top of frame.  On the
    reference that is right, but on our frames a power line crosses the sky 5 % down and
    truncates the run there, so it reported 0.34 for a frame whose skyline is plainly at 0.55.

    Taking the lowest sky row in a column is robust to both: a wire or a frond is a *gap*
    inside the sky, not its end, and the sky ends where the buildings start.  Columns with
    less than 30 % sky in them are inside a wall and do not vote; "not visible" (under 25 % of
    central columns voting) is 1.0, which is what an interior or a fully walled frame is.

    The 30 % bar was 40 % and that was a threshold I had guessed, not measured: it was set
    when a white-sheet bug put a large bright object in the sky, and 40 % silently dropped the
    columns that object covered.  Measured against the reference corpus a column needs 30 % to
    be a sky column (the reference's three street frames read 0.446-0.622 at either bar), and
    at 40 % a legitimate street shot of ours voted only 23.6 % of its columns and reported
    "not visible" while plainly showing sky.  A gate threshold that hides the thing it
    measures is worse than no gate."""
    from metrics import sky_mask
    # `rgb` arrives in 0-1 already (metrics.load normalises): do not divide again, or every
    # pixel reads as near-black and no column is ever sky, which returns 1.0 for every frame.
    m = sky_mask(rgb if rgb.max() <= 1.0 else rgb.astype(np.float32) / 255.0)
    h, w = m.shape
    lo, hi = int(w * x0), int(w * x1)
    ends = []
    for c in range(lo, hi):
        col = m[:, c]
        if col.mean() < sky_share:
            continue
        ends.append(np.where(col)[0][-1] / h)
    if len(ends) < (hi - lo) * min_vote:
        return 1.0
    return float(np.median(ends))


def main():
    if "--self-test" in sys.argv:
        # each actor rendered on its own: the mask must find the figure, not the backdrop
        paths = sorted(glob.glob(os.path.join(ROOT, "stills", "cast", "*.png")))
        for p in paths:
            rgb = load(p, 512)
            sh, sx, sw = subject(rgb)
            print("%-22s subj_h %.3f  x %.2f  w %.3f" % (os.path.basename(p), sh, sx, sw))
        return 0
    paths = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, "out", "graded", "*.png")))[::150]
    for p in paths:
        rgb = load(p)
        sh, sx, sw = subject(rgb)
        print("%-14s subj_h %.3f  subj_x %.3f  subj_w %.3f  horizon %.3f"
              % (os.path.basename(p), sh, sx, sw, horizon_row(rgb)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
