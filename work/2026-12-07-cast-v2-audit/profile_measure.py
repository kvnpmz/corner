"""profile_measure.py - the face's WIDTH PROFILE down its height, for two images, same code.

Numbers only. This is the measure G-CAST does not have: G-CAST says a head is 1/7 of a body,
which is true of a good head and of a bad one. Nothing in the pipeline says the jaw tapers.

The profile is scale-free (each width divided by the head's own max width) and starts at the
crown, so it compares a 98 px head with a 183 px head. Yaw foreshortens a 3/4 view, which
narrows every row roughly equally, so the RATIOS survive; absolute w/h does not.

usage: python3 profile_measure.py IMG --box x0,y0,x1,y1 --label NAME
"""
import argparse

import numpy as np
from PIL import Image


def load(path, box):
    im = Image.open(path).convert("RGB").crop(box)
    return np.asarray(im).astype(np.float32)


def skin_mask(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    return (r > g) & (g > b) & (r - b >= 14) & (lum >= 30) & (lum <= 235), lum


def widest_cc(mask):
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    cur = best = bestn = 0
    for y0 in range(h):
        for x0 in range(w):
            if mask[y0, x0] and not lab[y0, x0]:
                cur += 1
                st = [(y0, x0)]
                lab[y0, x0] = cur
                n = 0
                while st:
                    y, x = st.pop()
                    n += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not lab[yy, xx]:
                            lab[yy, xx] = cur
                            st.append((yy, xx))
                if n > bestn:
                    best, bestn = cur, n
    return lab == best


def profile(a, label):
    sm, lum = skin_mask(a)
    sm = widest_cc(sm)
    ys = np.nonzero(sm.any(axis=1))[0]
    y0, y1 = ys.min(), ys.max()
    W = []
    for y in range(y0, y1 + 1):
        xs = np.nonzero(sm[y])[0]
        W.append((xs.max() - xs.min() + 1) if len(xs) else 0)
    W = np.array(W, float)
    # head only: stop where the neck takes over (width collapses then rises again into the
    # shoulders). Find the chin as the last local minimum before a >12 % re-expansion.
    n = len(W)
    chin = n - 1
    for i in range(int(0.55 * n), n - 2):
        if W[i] < 0.62 * W.max() and W[i] < W[i + 1] * 0.97 and W[i] <= W[min(n - 1, i + 3)] * 0.98:
            chin = i
            break
    H = chin + 1
    Wh = W[:H]
    m = Wh.max()
    row = Wh / max(1.0, m)
    # sample at fixed fractions of head height
    fr = [0.02, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 0.97]
    vals = [float(row[min(H - 1, int(f * H))]) for f in fr]
    # jaw taper: width at 82 % of head height / max width; chin roundness: width at 97 %
    taper = float(row[min(H - 1, int(0.82 * H))])
    ch = float(row[max(0, min(H - 1, int(0.97 * H)))])
    # brow-to-chin thirds
    print("%-10s H=%d px  maxW=%d  (w/h %.3f)" % (label, H, int(m), m / max(1, H)))
    print("           y%%/H : " + " ".join("%5.0f" % (f * 100) for f in fr))
    print("           w/max: " + " ".join("%5.2f" % v for v in vals))
    print("           jaw@82%% %.2f   chin@97%% %.2f   temple@20%% %.2f   cheek@50%% %.2f"
          % (taper, ch, vals[2], vals[5]))
    return dict(H=H, maxw=float(m), wh=float(m / max(1, H)), taper=taper, chin=ch, vals=vals)


def eye_light(a, label):
    """Sclera brightness against the skin immediately beside it: the number that decides
    whether an eye reads as a PS2 eye (a dark slot with a glint) or as a doll's eye (a bright
    white almond)."""
    sm, lum = skin_mask(a)
    sm = widest_cc(sm)
    ys = np.nonzero(sm.any(axis=1))[0]
    y0 = ys.min()
    xs = np.nonzero(sm[y0 + int(0.30 * (ys.max() - y0))])[0]
    # the eye band: rows between 30 % and 45 % of the head's first 60 %
    band = lum[y0 + int(0.28 * (ys.max() - y0)):y0 + int(0.40 * (ys.max() - y0))]
    bsm = sm[y0 + int(0.28 * (ys.max() - y0)):y0 + int(0.40 * (ys.max() - y0))]
    v = band[bsm]
    if not len(v):
        print("%s: no eye band" % label)
        return
    print("%-10s eye-band luma p05 %5.1f p50 %5.1f p95 %5.1f  (skin p50 %5.1f) p05/p50 %.2f"
          % (label, np.percentile(v, 5), np.percentile(v, 50), np.percentile(v, 95),
             np.percentile(v, 50), np.percentile(v, 5) / max(1, np.percentile(v, 50))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--box", required=True)
    ap.add_argument("--label", default="face")
    a = ap.parse_args()
    img = load(a.image, tuple(int(v) for v in a.box.split(",")))
    profile(img, a.label)
    eye_light(img, a.label)


if __name__ == "__main__":
    main()
