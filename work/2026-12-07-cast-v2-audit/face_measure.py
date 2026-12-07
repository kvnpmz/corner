"""face_measure.py - numbers about a face crop, so a claim about a face is a measurement.

Read-only: it opens images and prints. It does not touch the film's tree.

usage: python3 face_measure.py IMAGE.png --box x0,y0,x1,y1 [--label NAME]

What it measures, and why each one is here:
  skin_mask      warm pixels (R>G>B, R-B>=18, 35<=lum<=225). The reference's wall is blue,
                 ours is a flat grey plate, so one mask serves both.
  head_w/head_h  from the skin mask's widest row and the crown-to-chin span. Reported as
                 width/height, which is the proportion G-CAST does NOT check.
  eye_frac       iris diameter / head width - the single number that decides whether a face
                 reads as PS2-era (small, dark, set deep) or as a doll (big, bright, on the
                 surface). Iris = darkest connected blob inside the upper-middle third.
  mouth_frac     mouth width / head width, from the dark line's horizontal extent.
  face_levels    how many distinct 8-bit luminance values 1 % or more of the face occupies,
                 and the largest single-step jump between adjacent rows. This is the
                 painted-value count: the brief says six flat values, so a face with 40 levels
                 is a gradient (modern), and a face with 4 bands is flat (era).
  cheek_range    p95-p5 luminance inside the cheek box, i.e. how much modelling the paint does.
  flat_frac      fraction of 8x8 blocks with std < 1 over the head bbox - the same measure
                 G-FLAT uses, applied to a head instead of a frame.
"""
import argparse
import sys

import numpy as np
from PIL import Image


def load(path, box=None, up=1):
    im = Image.open(path).convert("RGB")
    if box:
        im = im.crop(box)
    if up != 1:
        im = im.resize((im.width * up, im.height * up), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)


def masks(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    skin = (r > g) & (g > b) & (r - b >= 18) & (lum >= 35) & (lum <= 225)
    return skin, lum


def largest_cc(mask):
    """Largest 4-connected component, flood fill with a stack. No scipy in this env."""
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    cur = 0
    best, best_n = 0, 0
    for y0 in range(h):
        for x0 in range(w):
            if mask[y0, x0] and not lab[y0, x0]:
                cur += 1
                stack = [(y0, x0)]
                lab[y0, x0] = cur
                n = 0
                while stack:
                    y, x = stack.pop()
                    n += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not lab[yy, xx]:
                            lab[yy, xx] = cur
                            stack.append((yy, xx))
                if n > best_n:
                    best, best_n = cur, n
    return lab == best


def flat_frac(lum, bs=8):
    h, w = lum.shape
    h8, w8 = h // bs, w // bs
    out = []
    for y in range(h8):
        for x in range(w8):
            out.append(lum[y * bs:(y + 1) * bs, x * bs:(x + 1) * bs].std())
    out = np.array(out)
    return float((out < 1.0).mean())


def measure(a, label, cheek_box=None):
    skin_all, lum = masks(a)
    skin = largest_cc(skin_all)
    ys, xs = np.nonzero(skin)
    if not len(ys):
        print("%s: no skin found" % label)
        return {}
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    # widest row of the head: rows in the top 60 % of the mask (excludes shoulders)
    top = y0
    span = y1 - y0
    rows = []
    for y in range(y0, y0 + int(0.62 * span)):
        xs_r = np.nonzero(skin[y])[0]
        if len(xs_r):
            rows.append((xs_r.max() - xs_r.min(), y))
    head_w, head_w_row = max(rows)
    # chin = lowest row whose width is >= 25 % of head width (drops the neck taper)
    chin = y1
    for y in range(y1, y0, -1):
        xs_r = np.nonzero(skin[y])[0]
        if len(xs_r) and (xs_r.max() - xs_r.min()) >= 0.25 * head_w:
            chin = y
            break
    head_h = chin - top
    # iris: darkest pixels of the head box in the upper 60 %
    box = lum[top:top + int(0.60 * head_h), x0:x1 + 1]
    inskin = skin[top:top + int(0.60 * head_h), x0:x1 + 1]
    cand = box[inskin]
    thr = np.percentile(cand, 2.0)
    dark = (box <= thr) & inskin
    # keep only blobs that are wide-ish and in the middle band (iris, not brow or nostril)
    iy = np.nonzero(dark)[0]
    iris = 0
    if len(iy):
        ys2, xs2 = np.nonzero(dark)
        # cluster by coarse x for the two eyes; take the median blob span as the iris
        spans = []
        for cx in np.unique((xs2 // max(1, int(0.06 * head_w)))):
            sel = (xs2 // max(1, int(0.06 * head_w))) == cx
            spans.append((xs2[sel].max() - xs2[sel].min() + 1, ys2[sel].max() - ys2[sel].min() + 1))
        spans = [s for s in spans if 0.02 * head_w < s[0] < 0.20 * head_w]
        if spans:
            iris = float(np.median([s[0] for s in spans]))
    # mouth: darkest row band in the lower third of the face, its widest dark run
    mb0 = top + int(0.62 * head_h)
    mb1 = top + int(0.90 * head_h)
    mband = lum[mb0:mb1, x0:x1 + 1]
    mskin = skin[mb0:mb1, x0:x1 + 1]
    if mskin.any():
        mthr = np.percentile(mband[mskin], 12.0)
        mdark = (mband <= mthr) & mskin
        mouth = 0
        for y in range(mdark.shape[0]):
            xs_r = np.nonzero(mdark[y])[0]
            if len(xs_r):
                mouth = max(mouth, int(xs_r.max() - xs_r.min() + 1))
    else:
        mouth = 0
    # painted-value count on the face only
    fbox = lum[top:chin + 1, x0:x1 + 1]
    fskin = skin[top:chin + 1, x0:x1 + 1]
    vals = np.round(fbox[fskin]).astype(int)
    hist = np.bincount(vals, minlength=256) / max(1, len(vals))
    levels = int((hist >= 0.01).sum())
    rowmeans = fbox[fskin].reshape(-1)[:0]  # unused; keep for clarity
    # largest single-row jump in mean luminance across the face
    row_l = []
    for y in range(top, chin + 1):
        m = skin[y, x0:x1 + 1]
        if m.sum() > 0.15 * head_w:
            row_l.append(lum[y, x0:x1 + 1][m].mean())
    row_l = np.array(row_l)
    jump = float(np.abs(np.diff(row_l)).max()) if len(row_l) > 2 else 0.0
    # cheek patch, given in face-normalised coords, or default: mid-face right side
    if cheek_box is None:
        cx0 = x0 + int(0.58 * head_w)
        cx1 = x0 + int(0.88 * head_w)
        cy0 = top + int(0.50 * head_h)
        cy1 = top + int(0.72 * head_h)
    else:
        cx0, cy0, cx1, cy1 = cheek_box
    ch = lum[cy0:cy1, cx0:cx1]
    chm = skin[cy0:cy1, cx0:cx1]
    if chm.any():
        v = np.sort(ch[chm])
        cheek_range = float(np.percentile(v, 95) - np.percentile(v, 5))
        cheek_mean = float(v.mean())
    else:
        cheek_range = cheek_mean = 0.0
    out = dict(label=label, px=(x1 - x0 + 1, head_h), head_w=float(head_w), head_h=float(head_h),
               wh=float(head_w) / max(1, head_h), eye_frac=iris / max(1e-6, head_w),
               mouth_frac=mouth / max(1e-6, head_w), levels=levels, row_jump=jump,
               cheek_range=cheek_range, cheek_mean=cheek_mean,
               flat=flat_frac(lum[y0:y1 + 1, x0:x1 + 1]))
    print("%-10s head %3.0fx%-3.0f px  w/h %.3f  iris/head_w %.3f  mouth/head_w %.3f  "
          "levels %2d  row-jump %5.1f  cheek p95-p5 %5.1f (mean %5.1f)  flat %.3f"
          % (label, out["px"][0], out["head_h"], out["wh"], out["eye_frac"], out["mouth_frac"],
             out["levels"], out["row_jump"], out["cheek_range"], out["cheek_mean"], out["flat"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--box", default=None)
    ap.add_argument("--up", type=int, default=1)
    ap.add_argument("--label", default="face")
    ap.add_argument("--cheek", default=None)
    a = ap.parse_args()
    box = tuple(int(v) for v in a.box.split(",")) if a.box else None
    cheek = None
    img = load(a.image, box, a.up)
    measure(img, a.label, cheek)


if __name__ == "__main__":
    sys.exit(main())
