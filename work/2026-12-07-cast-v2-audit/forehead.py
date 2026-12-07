"""forehead.py - the forehead band, in the two faces: hairline->brow as a fraction of head height.

The classic difference between an era head and a modern one is not detail, it is where the hair
starts. A low hairline makes a small forehead, a heavy brow and a "cap" read; a high one gives the
brow room to be a form. It is a fraction of head height, so it survives scale and yaw.

Method: along the head's vertical midline, find the lowest row of hair (dark, low-chroma) and the
topmost row of the brow (the darkest band of skin below the hairline), in a column band 40 % of
the head wide, centred on the head.
"""
import sys

import numpy as np
from PIL import Image


def run(p, x0, y0, x1, y1, label):
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)[y0:y1, x0:x1]
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    h, w = lum.shape
    col = lum[:, int(0.40 * w):int(0.60 * w)].mean(axis=1)
    hair = col < 0.55 * np.percentile(col, 70)
    rows = np.nonzero(hair)[0]
    if not len(rows):
        print("%s: no hair" % label)
        return
    hairline = rows.min()
    # brow: the darkest run in the 25-50 % band below the hairline
    seg = col[hairline:int(hairline + 0.5 * (h - hairline))]
    brow = hairline + int(np.argmin(seg))
    head = h - hairline
    print("%-8s hairline %.2f of frame-box   brow %.2f   forehead %.2f of head height "
          "(head from hairline = %d px)" % (label, hairline / h, brow / h,
                                            (brow - hairline) / max(1, h - hairline), head))


if __name__ == "__main__":
    run("/workspace/work/2026-12-06-gta-sa-refs/ref/frames/09-face-3q-closeup.png",
        470, 128, 660, 300, "ref-09")
    run("/workspace/work/2026-12-06-gta-sa-corner/stills/q_face.png", 150, 120, 340, 350, "ours")
