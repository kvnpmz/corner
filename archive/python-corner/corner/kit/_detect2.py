"""_detect2.py - why the subject detector finds nothing on frames that plainly have people.

Frame 03 has four men filling the lower half and the detector returns 0.0.  A gate that returns
"no subject" for a frame with four subjects is useless, so before choosing a measure I need to
see what the mask actually looks like.  This dumps, for one frame: the per-component bbox, its
height, width and area share, and which constraint rejected it.

usage: python3 kit/_detect2.py FRAME [--y0 0.28] [--k 1.6]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

W = 960


def load(p, w=W):
    im = Image.open(p).convert("RGB")
    h = max(1, round(im.height * w / im.width))
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255.0


def grey(rgb):
    return rgb @ np.array([0.299, 0.587, 0.114], np.float32)


def main():
    p = sys.argv[1]
    y0 = float(sys.argv[sys.argv.index("--y0") + 1]) if "--y0" in sys.argv else 0.28
    k = float(sys.argv[sys.argv.index("--k") + 1]) if "--k" in sys.argv else 1.6
    rgb = load(p)
    g = grey(rgb)
    h, w = g.shape
    band = g[int(h * y0):]
    bg = np.median(band, axis=1, keepdims=True)
    mad = np.median(np.abs(band - bg), axis=1, keepdims=True)
    dev = np.abs(band - bg) / (1.4826 * np.maximum(mad, 1e-3))
    raw = dev > k
    print("frame %s  shape %s  mask share %.3f" % (p.split("/")[-1], g.shape, raw.mean()))
    for tag, mask in (("raw", raw),
                      ("closed", ndimage.binary_closing(raw, np.ones((9, 5))))):
        lab, n = ndimage.label(mask)
        print("  %-7s components %d" % (tag, n))
        sizes = ndimage.sum(mask, lab, range(1, n + 1))
        order = np.argsort(sizes)[::-1][:6]
        objs = ndimage.find_objects(lab)
        for i in order:
            kk = int(i) + 1
            sl = objs[kk - 1]
            if sl is None:
                continue
            hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
            area = sizes[i]
            why = []
            if hh < h * 0.12:
                why.append("short")
            if hh < 1.15 * ww:
                why.append("not-tall")
            if area < h * w * 0.0015:
                why.append("small")
            print("    #%d h=%.3f w=%.3f area=%.4f %s" % (
                kk, hh / h, ww / w, area / (h * w), ",".join(why) or "PASS"))


if __name__ == "__main__":
    main()
