"""One column of the picture through the frames of a shot, version beside version.

Usage: slices.py OUT.png X Y0 Y1 FIRST END LABEL=frames.rgb [LABEL=frames.rgb ...]

Each pane shows rows Y0 to Y1 of column X (five columns averaged), with time running left to
right from frame FIRST to END, twelve times wider and five times taller than the data.  A line
that drifts smoothly draws a smooth streak.  A line that moves in steps draws a stair.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

N, H, W = 300, 1280, 720
target, x, y0, y1, first, end = sys.argv[1], *(int(a) for a in sys.argv[2:7])
panes = []
for pair in sys.argv[7:]:
    label, path = pair.split("=", 1)
    frames = np.memmap(path, np.uint8, "r", shape=(N, H, W, 3))
    cut = np.stack([np.asarray(frames[t][y0:y1, x - 2:x + 3]).mean(1) for t in range(first, end)], 1)
    pane = np.kron(np.round(cut).astype(np.uint8), np.ones((5, 12, 1), np.uint8))
    head = Image.new("RGB", (pane.shape[1], 22), "black")
    ImageDraw.Draw(head).text((6, 5), label, fill="white")
    panes += [np.concatenate([np.asarray(head), pane], 0), np.full((pane.shape[0] + 22, 8, 3), 255, np.uint8)]
Image.fromarray(np.concatenate(panes[:-1], 1)).save(target)
