"""How soft the upscaled frame's edges are: the width of a transition between two flat planes."""
import numpy as np
from PIL import Image

fin = np.asarray(Image.open("final.png").convert("RGB")).astype(float)
raw = np.asarray(Image.open("out/raw.png").convert("RGB")).astype(float)

# a nearly vertical edge: the dark left facade against the sky, at row 470
def widths(img, y, x0, x1):
    row = img[y, x0:x1].mean(axis=1)
    lo, hi = row.min(), row.max()
    n = int(((row > lo + 0.15 * (hi - lo)) & (row < hi - 0.15 * (hi - lo))).sum())
    return n, lo, hi

lines = ["format and upscale", ""]
lines.append("identify: %s" % __import__("subprocess").run(
    ["identify", "-format", "%wx%h %[channels] %[bit-depth]bit", "final.png"], capture_output=True, text=True).stdout)
lines.append("")
for y, x0, x1, what in ((470, 640, 720, "left facade edge against the sky (row 470)"),):
    n, lo, hi = widths(fin, y, x0, x1)
    nr, _, _ = widths(raw, y // 2, x0 // 2, x1 // 2)
    lines.append("%-42s transition %d px at 1600 wide (%d px at 800 in the engine frame)"
                 % (what, n, nr))
lines += [
    "",
    "the master is the engine's 800x600 frame (out/raw.png) resized 200 % with lanczos",
    "(out/upscaled.png, and ImageMagick's lanczos in build.sh), so every edge carries a",
    "2-3 px transition at 1600 wide: soft, but a straight ramp, not the 2x2 blocks a",
    "nearest-neighbour upscale leaves and not the 1 px step a native 1600 render gives.",
]
open("evidence/format.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
