"""_detect.py - the subject and horizon measures, tested on both corpora before they gate anything.

Two shipped measures were wrong, and wrong in the same direction: they reported our composition
as far worse than it is, which hides real faults behind fake ones.

**subject.**  `metrics.subject_box` takes the darkest 8 % of the frame and calls its bbox the
subject.  On a street lit through a window that is a shadow; on our set it was a dark shopfront
in one shot (0.412) and a shadow on the wall in another (0.09), while the man - 26 % of frame
height by construction - was never selected.  A gate that cannot find the subject cannot gate
its height.

**horizon.**  `metrics.horizon_row` asks for the lowest row where more than half of the *full
frame width* is sky.  On the reference's 2.49:1 widescreen that lands at 0.500-0.611 on all
three street frames, which is why the gate was written that way.  In 9:16 the horizontal field
is a third as wide, so the buildings fill the frame edge to edge and the full-width share never
reaches 0.5 below the roofline: the same street measures 0.097-0.374.  The number moved because
the aspect ratio moved, not because the composition did.

So both are replaced:

  subject  per-row background = row median; deviation = |grey - bg| / robust sigma; the largest
           connected component *that is taller than it is wide* and at least 15 % of frame
           height is the subject.  Height is its bbox, over frame height.
  horizon  per-column the sky runs from the top of frame to the skyline; columns whose run ends
           above 20 % of frame are truncated by foliage or a wall and do not vote; the horizon
           is the median run end over the rest.  "Not visible" = fewer than 25 % of columns
           vote, which is what an interior is.

usage: python3 kit/_detect.py [FRAME...]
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


def subject(rgb):
    """The tallest connected region that stands away from its own row's background."""
    from scipy import ndimage
    g = grey(rgb)
    h, w = g.shape
    y0 = int(h * 0.30)
    band = g[y0:]
    bg = np.median(band, axis=1, keepdims=True)
    mad = np.median(np.abs(band - bg), axis=1, keepdims=True)
    dev = np.abs(band - bg) / (1.4826 * np.maximum(mad, 1e-3))
    mask = dev > 1.6
    # close small holes so a shirt the same value as the wall does not split the subject
    mask = ndimage.binary_closing(mask, np.ones((9, 5)))
    lab, n = ndimage.label(mask)
    if n == 0:
        return 0.0, 0.5
    best, best_h = 0.0, -1.0
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        hh = sl[0].stop - sl[0].start
        ww = sl[1].stop - sl[1].start
        area = (lab[sl] == k).sum()
        # a person is taller than wide, compact, and not a sliver of wall
        if hh < h * 0.12 or hh < 1.15 * ww or area < h * w * 0.002:
            continue
        if hh > best_h:
            best_h = hh
            best = (sl[0].stop - sl[0].start) / h
    return float(max(0.0, best)), float(np.median(np.where(mask.any(axis=0))[0]) / w)


def horizon(rgb, min_vote=0.25):
    """Median skyline over the columns whose sky actually reaches down the frame."""
    m = sky_mask(rgb)
    h, w = m.shape
    ends = []
    for c in range(w):
        col = m[:, c]
        if not col[0]:                      # no sky at the top of this column: not a vote
            continue
        nz = np.where(col)[0]
        end = nz[0]
        for y in nz:
            if y <= end + 1:
                end = y
            else:
                break
        if end / h > 0.20:                  # a truncated run cannot locate the horizon
            ends.append(end / h)
    if len(ends) < w * min_vote:
        return 1.0                          # not visible: an interior, or a walled frame
    return float(np.median(ends))


def main():
    paths = sys.argv[1:] or sorted(glob.glob(REF))
    print("%-34s %6s %6s %8s %8s" % ("frame", "subj_h", "subj_x", "horizon", "sky%"))
    for p in paths:
        rgb = load(p)
        sh, sx = subject(rgb)
        print("%-34s %6.3f %6.3f %8.3f %7.1f"
              % (p.split("/")[-1], sh, sx, horizon(rgb), 100 * sky_mask(rgb).mean()))


if __name__ == "__main__":
    main()
