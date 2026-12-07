"""metrics.py - the metric vector, measured one way only.

Every number the film is judged on comes from here, so the reference set and the film are
measured by identical code.  Frames are normalised to 960 px wide first (lanczos), because the
reference is 1920 and the master is 720: without that, every high-frequency comparison is a
comparison of resolutions.

**Three of these measures were rewritten after the reference corpus was run through them**, and
the reason matters more than the new code: each one had been scoring the *reference* as a
failure, which means it was measuring something other than what its name says.  A gate that
cannot reproduce the reference's own numbers is not a gate.

  flat        fraction of 8x8 blocks (greyscale) with std < 1.  Unchanged, and the one metric
              that separates the 12 authentic frames (0.037-0.657) from the untextured baseline
              (0.812-0.891) with no overlap.  Read at 960 wide.
  sat_mean    mean HSV saturation.  Reference 0.17-0.59; gate >= 0.30.
  sat_p95     95th percentile saturation.
  p5/p50/p95  luminance percentiles.  Recorded, never gated: the reference spans p50 21-157.
  c_lo/c_hi   share of pixels under 32 and over 224.
  hf          mean absolute first difference of greyscale.  RECORDED ONLY - it overlaps
              between the reference and the film (00-DECISIONS.md retraction, kept in force).
  sky         mean colour of the sky pixels in the top quarter, as hex.
  sky_steps   (REWRITTEN) the largest adjacent step in mean luminance across five slices of
              the top 40 %, **counting only sky pixels**.  It used to average every pixel in
              the slice, so the reference's eyebrow-frame scored 48.7 because its slices
              contained a lit wall, and it now reads 1.5.  The property G-SKY names is that
              the sky is a gradient, so the measure has to look at the sky.
  subj_h      (REWRITTEN) height of the subject as a fraction of frame height.
  subj_x      its centre x, as a fraction of width.
  horizon     (REWRITTEN) the skyline down the street: the median row at which the sky stops,
              over the central columns whose sky reaches below 20 % of frame.

usage: python3 src/metrics.py IMAGE...        (-v prints the block map)
"""
import json
import sys

import numpy as np
from PIL import Image

W = 960


def load(path, w=W):
    im = Image.open(path).convert("RGB")
    h = max(1, round(im.height * w / im.width))
    if im.size != (w, h):
        im = im.resize((w, h), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0


def grey(rgb):
    return rgb @ np.array([0.299, 0.587, 0.114], np.float32)


def flat_fraction(g, block=8):
    h, w = g.shape
    hb, wb = h // block, w // block
    b = g[:hb * block, :wb * block].reshape(hb, block, wb, block).transpose(0, 2, 1, 3)
    std = b.reshape(hb, wb, -1).std(axis=2) * 255.0
    return float((std < 1.0).mean())


def flat_map(g, block=8):
    h, w = g.shape
    hb, wb = h // block, w // block
    b = g[:hb * block, :wb * block].reshape(hb, block, wb, block).transpose(0, 2, 1, 3)
    return b.reshape(hb, wb, -1).std(axis=2) * 255.0


def saturation(rgb):
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    return np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0.0)


def sky_mask(rgb):
    """Sky-like: bluish, and brighter than the set below it.  One definition, used by every
    measure that needs to know what is sky and what is wall.

    Do not tighten the blue term to `b > r + constant` in 0-1 units on both sides "for safety":
    that is what this test was, and on our pale horizon band (a #90A4B4 haze, which is the
    reference's own measured sky at 45 %) it stops matching and the horizon reads 1.0 for a
    frame with a third of its area in sky.  The blue relationship is the *hint*; brightness is
    the discriminating term."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (b >= r) & (grey(rgb) > 0.35)


def sky_steps(rgb):
    """Mean luminance of five slices of the top 40 %, **over sky pixels only**; the largest
    adjacent step in 0-255.  Slices with under 5 % sky do not vote, and only the contiguous run
    of sky-bearing slices is compared, because a slice with no sky in it says nothing about
    whether the sky is banded."""
    g = grey(rgb)
    m = sky_mask(rgb)
    top = int(g.shape[0] * 0.40)
    edges = np.linspace(0, top, 6).astype(int)
    vals = []
    for i in range(5):
        a, b = edges[i], edges[i + 1]
        sel = m[a:b]
        vals.append(255 * g[a:b][sel].mean() if sel.mean() >= 0.05 else float("nan"))
    v = np.array(vals, float)
    ok = ~np.isnan(v)
    if ok.sum() < 2:
        return 0.0, [None if np.isnan(x) else round(float(x), 1) for x in v]
    w = np.where(ok)[0]
    # only a contiguous run of sky slices can have a step between them
    runs, cur = [], [w[0]]
    for k in w[1:]:
        if k == cur[-1] + 1:
            cur.append(k)
        else:
            runs.append(cur)
            cur = [k]
    runs.append(cur)
    best = 0.0
    for r in runs:
        if len(r) > 1:
            best = max(best, float(np.abs(np.diff(v[r])).max()))
    return best, [None if np.isnan(x) else round(float(x), 1) for x in v]


def _subj_detect(rgb):
    """Return (h, x, w) of the largest figure-shaped component, in frame fractions."""
    from scipy import ndimage
    g = grey(rgb)
    h, w = g.shape
    y0 = int(h * 0.28)                     # a vertical frame stages the subject low
    band = g[y0:]
    bg = np.median(band, axis=1, keepdims=True)
    mad = np.median(np.abs(band - bg), axis=1, keepdims=True)
    dev = np.abs(band - bg) / (1.4826 * np.maximum(mad, 1e-3))
    mask = dev > 1.6
    # close small holes: a shirt the same value as the wall behind it must not split the figure
    mask = ndimage.binary_closing(mask, np.ones((9, 5)))
    lab, n = ndimage.label(mask)
    if n == 0:
        return 0.0, 0.5, 0.0
    best = (0.0, 0.5, 0.0, 0)              # h, x, w, score
    objs = ndimage.find_objects(lab)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    for k in range(1, n + 1):
        sl = objs[k - 1]
        if sl is None:
            continue
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        area = float(sizes[k - 1])
        # A figure is at least 15 % of frame high, roughly 1.4-4.5 times taller than wide
        # (a standing person through a 24-50 mm lens), solid enough not to be a wire, and only
        # a small share of the frame - a whole wall is not a person.
        if hh < h * 0.15 or hh > h * 0.80:
            continue
        ratio = hh / max(1.0, ww)
        if not (1.25 <= ratio <= 5.0):
            continue
        if area < hh * ww * 0.20 or area < h * w * 0.001:
            continue
        # prefer tall and solid; a hand in front of the lens is not the subject
        score = (hh / h) * min(1.0, area / (hh * ww))
        if score > best[3]:
            best = (hh / h, (sl[1].start + sl[1].stop) / 2.0 / w, ww / w, score)
    return best[0], best[1], best[2]


def subject_box(rgb):
    """The subject: the tallest figure-shaped component that stands away from its row's
    background.

    This used to take the darkest 8 % of the frame and call the bbox of that the subject.  On a
    filmed street that is a shadow, or a dark shopfront, or a window: it reported 0.09 for a
    frame whose man is 31 % of frame height by construction, and 0.72 for a frame where it had
    selected a palm trunk.  A measure that cannot find the subject cannot gate the subject's
    height, and it was hiding real framing faults behind a number that looked like one."""
    try:
        from scipy import ndimage          # noqa: F401
    except ImportError:                    # a fallback that at least cannot crash
        g = grey(rgb)
        h = g.shape[0]
        dark = g < max(0.22, np.percentile(g, 8))
        rows = dark[int(h * 0.06):int(h * 0.98)].mean(axis=1)
        ys = np.where(rows > 0.4 * rows.max())[0]
        if not len(ys):
            return 0.0, 0.5
        return float((ys[-1] - ys[0] + 1) / h), 0.5
    h, x, _ = _subj_detect(rgb)
    return float(h), float(x)


def horizon_row(rgb, min_vote=0.25, x0=0.22, x1=0.78):
    """The skyline down the street.

    The shipped version asked for the lowest row where more than half of the *full frame width*
    is sky.  That is a widescreen reading: on the reference's 2.49:1 frames the buildings sit in
    the outer thirds and it lands at 0.500-0.611 on all three street shots, which is why it was
    written that way.  In 9:16 the horizontal field is a third as wide, so the street fills the
    frame edge to edge and the full-width share never reaches 0.5 below the roofline - the same
    composition measured 0.097-0.374.  The number moved because the aspect ratio moved.

    So: for each column, the sky runs from the top of frame down to the skyline; a column whose
    run ends above 20 % of frame is truncated by a wall or a foliage card and does not vote; the
    horizon is the median run end over the middle 56 % of columns.  "Not visible" (fewer than
    25 % of those columns vote) is 1.0."""
    m = sky_mask(rgb)
    h, w = m.shape
    lo, hi = int(w * x0), int(w * x1)
    ends = []
    for c in range(lo, hi):
        col = m[:, c]
        if not col[0]:
            continue
        nz = np.where(col)[0]
        end = nz[0]
        for y in nz:
            if y <= end + 1:
                end = y
            else:
                break
        if end / h > 0.20:
            ends.append(end / h)
    if len(ends) < (hi - lo) * min_vote:
        return 1.0
    return float(np.median(ends))


def vector(path):
    rgb = load(path)
    g = grey(rgb)
    sat = saturation(rgb)
    m = sky_mask(rgb)
    top = rgb[: max(1, g.shape[0] // 4)]
    mt = m[: max(1, g.shape[0] // 4)]
    sstep, slices = sky_steps(rgb)
    subj_h, subj_x = subject_box(rgb)
    p5, p50, p95 = [float(np.percentile(g, q) * 255) for q in (5, 50, 95)]
    hf = float(np.abs(np.diff(g, axis=0)).mean() * 255)
    sky_px = top[mt] if mt.any() else top.reshape(-1, 3)
    return {
        "flat": round(flat_fraction(g), 4),
        "sat_mean": round(float(sat.mean()), 4),
        "sat_p95": round(float(np.percentile(sat, 95)), 4),
        "p5": round(p5, 1), "p50": round(p50, 1), "p95": round(p95, 1),
        "c_lo": round(float((g < 0.125).mean()), 4),
        "c_hi": round(float((g > 0.878).mean()), 4),
        "hf": round(hf, 2),
        "sky": "#%02X%02X%02X" % tuple(
            int(round(c * 255)) for c in sky_px.reshape(-1, 3).mean(0)),
        "sky_share": round(float(m.mean()), 4),
        "sky_steps": round(sstep, 1),
        "sky_slices": slices,
        "subj_h": round(subj_h, 3),
        "subj_x": round(subj_x, 3),
        "horizon": round(horizon_row(rgb), 3),
    }


def block_map_text(path, cols=48):
    """An ASCII map of the flat blocks: '#' flat, '.' textured.  Cheap way to see WHICH
    regions are flat, which is what a fix needs to know."""
    rgb = load(path)
    m = flat_map(grey(rgb))
    hb, wb = m.shape
    out = []
    for r in range(0, hb, max(1, hb // 24)):
        row = ""
        for c in range(0, wb, max(1, wb // cols)):
            row += "#" if m[r, c] < 1.0 else "."
        out.append(row)
    return "\n".join(out)


def main():
    verbose = "-v" in sys.argv
    paths = [a for a in sys.argv[1:] if not a.startswith("-")]
    res = {}
    for p in paths:
        v = vector(p)
        res[p.split("/")[-1]] = v
        print(p.split("/")[-1], json.dumps(v))
        if verbose:
            print(block_map_text(p))
            print()
    if len(res) > 1:
        flats = [v["flat"] for v in res.values()]
        print("flat: min %.3f  median %.3f  max %.3f" %
              (min(flats), float(np.median(flats)), max(flats)))


if __name__ == "__main__":
    main()
