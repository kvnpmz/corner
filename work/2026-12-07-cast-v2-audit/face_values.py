"""face_values.py - the face's VALUE STRUCTURE, for the reference and for ours, same code.

A PS2 face is six or seven flat values with one dark slot for the eye and a dark jaw band; a
modern face is a smooth ramp.  The number that separates them is not the pixel count of the
atlas (ours is 256 px, larger than the reference's effective resolution at this crop) - it is
how many distinct values the delivered face actually shows, and how much of the face is dark.

Patches are placed RELATIVE to the measured head bbox, so they land on the same feature on a
98 px head and a 183 px head.

usage: python3 face_values.py IMG --box x0,y0,x1,y1 --label NAME
"""
import argparse

import numpy as np
from PIL import Image


def load(p, box):
    return np.asarray(Image.open(p).convert("RGB").crop(box)).astype(np.float32)


def skin_cc(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    m = (r > g) & (g > b) & (r - b >= 14) & (lum >= 25) & (lum <= 238)
    h, w = m.shape
    lab = np.zeros((h, w), np.int32)
    best, bestn, cur = None, 0, 0
    for y0 in range(h):
        for x0 in range(w):
            if m[y0, x0] and not lab[y0, x0]:
                cur += 1
                st = [(y0, x0)]
                lab[y0, x0] = cur
                n = 0
                ymin = ymax = xmin = xmax = None
                while st:
                    y, x = st.pop()
                    n += 1
                    ymin = y if ymin is None else min(ymin, y)
                    ymax = y if ymax is None else max(ymax, y)
                    xmin = x if xmin is None else min(xmin, x)
                    xmax = x if xmax is None else max(xmax, x)
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not lab[yy, xx]:
                            lab[yy, xx] = cur
                            st.append((yy, xx))
                if n > bestn:
                    bestn, best = n, (ymin, ymax, xmin, xmax)
    return best, lab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--box", required=True)
    ap.add_argument("--label", default="face")
    ap.add_argument("--neck", default="0", help="fraction of head height to clip at the chin")
    a = ap.parse_args()
    img = load(a.image, tuple(int(v) for v in a.box.split(",")))
    bb, lab = skin_cc(img)
    y0, y1, x0, x1 = bb
    H = y1 - y0 + 1
    W = x1 - x0 + 1
    lum = 0.299 * img[..., 0] + 0.587 * img[..., 1] + 0.114 * img[..., 2]
    keep = lab == lab[y0 + H // 2, (x0 + x1) // 2] if lab[y0 + H // 2, (x0 + x1) // 2] else lab > 0

    # the face proper: stop at the chin, which is where the widest-lower-row rule puts it
    chin = y0 + H - 1
    for y in range(y0 + H - 1, y0 + int(0.6 * H), -1):
        xs = np.nonzero(keep[y])[0]
        if len(xs) and (xs.max() - xs.min()) < 0.55 * W:
            chin = y
            break
    fh = chin - y0 + 1
    patches = {
        "forehead":  (0.30, 0.08, 0.70, 0.20),
        "brow":      (0.25, 0.22, 0.45, 0.30),
        "eye_L":     (0.25, 0.30, 0.45, 0.40),
        "cheek_lit": (0.55, 0.42, 0.80, 0.55),
        "cheek_shd": (0.18, 0.42, 0.35, 0.55),
        "nose":      (0.44, 0.42, 0.56, 0.60),
        "mouth":     (0.38, 0.68, 0.62, 0.76),
        "jaw":       (0.20, 0.80, 0.40, 0.94),
        "chin":      (0.40, 0.90, 0.60, 0.99),
    }
    print("%s  head %dx%d  face height %d px" % (a.label, W, H, fh))
    out = {}
    for k, (u0, v0, u1, v1) in patches.items():
        px0, px1 = int(x0 + u0 * W), int(x0 + u1 * W)
        py0, py1 = int(y0 + v0 * fh), int(y0 + v1 * fh)
        p = img[py0:py1, px0:px1].reshape(-1, 3)
        if not len(p):
            continue
        L = 0.299 * p[:, 0] + 0.587 * p[:, 1] + 0.114 * p[:, 2]
        mean = p.mean(0)
        out[k] = float(L.mean())
        print("  %-10s %s  L %5.1f  (p05 %5.1f p95 %5.1f)" %
              (k, "#" + "".join("%02X" % int(v) for v in mean), L.mean(),
               np.percentile(L, 5), np.percentile(L, 95)))
    # dark share and level count over the face
    face = lum[y0:y0 + fh, x0:x1 + 1]
    fmask = keep[y0:y0 + fh, x0:x1 + 1]
    v = face[fmask]
    p50 = np.percentile(v, 50)
    print("  face L p05 %.1f p50 %.1f p95 %.1f   share below p50*0.75: %.3f   "
          "max-min %.1f" % (np.percentile(v, 5), p50, np.percentile(v, 95),
                            float((v < 0.75 * p50).mean()), v.max() - v.min()))
    print("  key contrast: lit cheek - shadow cheek = %.1f" %
          (out.get("cheek_lit", 0) - out.get("cheek_shd", 0)))
    print("  forehead - jaw = %.1f   brow - jaw = %.1f"
          % (out.get("forehead", 0) - out.get("jaw", 0), out.get("brow", 0) - out.get("jaw", 0)))


if __name__ == "__main__":
    main()
