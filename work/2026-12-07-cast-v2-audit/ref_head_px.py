"""ref_head_px.py - the head's pixel height in the two reference frames that contain a figure.

The close-up (09) is the face's target; the street frame (03) is the DISTANCE target. They are
not the same head size, and which one the film is judged against decides what a v2 pass can fix.

Method: the vest is the brightest large region and the hair is the darkest band above it, the
same two landmarks the film frames are measured with (figure_px.py), so the numbers are
comparable across pictures.
"""
import sys

import numpy as np
from PIL import Image


def measure(p, x0, x1, y0, y1, thr=150):
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
    sub = a[y0:y1, x0:x1]
    lum = 0.299 * sub[..., 0] + 0.587 * sub[..., 1] + 0.114 * sub[..., 2]
    bright = lum > thr
    rows = [y for y in range(bright.shape[0]) if bright[y].sum() >= 12]
    if not rows:
        print("%s: no vest" % p.split("/")[-1])
        return
    vest_top = rows[0]
    dark = lum < 60
    drows = [y for y in range(0, vest_top - 2) if dark[y].sum() >= 10]
    crown = drows[0] if drows else 0
    head = vest_top - crown
    print("%-28s crown %4d  vest-top %4d  head %3d px  (%.1f %% of a 772 px frame)"
          % (p.split("/")[-1], y0 + crown, y0 + vest_top, head, 100.0 * head / a.shape[0]))
    for mm, what in ((260, "head height"), (35, "nose proj"), (31, "eye width"),
                     (48, "mouth width"), (12, "iris")):
        print("      %-12s %3d mm -> %4.1f px" % (what, mm, mm / 260.0 * head))


if __name__ == "__main__":
    measure("/workspace/work/2026-12-06-gta-sa-refs/ref/frames/09-face-3q-closeup.png",
            420, 720, 100, 340, 150)
    measure("/workspace/work/2026-12-06-gta-sa-refs/ref/frames/03-street-dialogue-day.png",
            860, 1080, 360, 700, 150)
