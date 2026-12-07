"""One sheet showing the four candidate body faults, marked on OUR OWN figure.

Rendered from the exported GLB (media/cast/carl.glb) at 2x size so the marks are legible.
A - torso depth: nothing to see from the front, so a 3/4 view is used.
B - arm/torso: the arm has sunk into the chest, so there is no gap at the armpit.
C - legs: straight tubes, no knee/calf shape.
D - head size: measured against the figure, not an absolute.
E - the hand inside the thigh (the only collision you can see at 1:1).
"""
from PIL import Image, ImageDraw, ImageFont

views = [("pv_full_big.png", "FRONT", None), ("pv_full90_big.png", "SIDE", None)]
TH = 700
cells = []
for p, label, _ in views:
    im = Image.open("/workspace/work/2026-12-07-cast-v2-audit/" + p).convert("RGB")
    import numpy as np
    a = np.asarray(im).astype(np.int16)
    fg = np.abs(a - np.array([40, 43, 45], np.int16)).max(axis=2) > 12
    ys, xs = np.nonzero(fg)
    c = im.crop((xs.min() - 6, ys.min() - 6, xs.max() + 7, ys.max() + 7))
    s = TH / c.height
    c = c.resize((max(1, int(c.width * s)), TH), Image.LANCZOS)
    cells.append((label, c))

W = sum(c.width for _, c in cells) + 60
out = Image.new("RGB", (W, TH + 40), (26, 26, 28))
d = ImageDraw.Draw(out)
x = 10
boxes = {}
for label, c in cells:
    d.text((x, 8), label, fill=(255, 255, 0))
    out.paste(c, (x, 28))
    boxes[label] = (x, 28, c.width, c.height)
    x += c.width + 30

fx, fy, fw, fh = boxes["FRONT"]
d.rectangle([fx + int(0.30 * fw), fy + int(0.10 * fh), fx + int(0.72 * fw), fy + int(0.20 * fh)], outline=(0, 255, 128), width=2)
d.text((fx - 2, fy + int(0.075 * fh)), "A", fill=(0, 255, 128))
d.rectangle([fx + int(0.22 * fw), fy + int(0.21 * fh), fx + int(0.34 * fw), fy + int(0.40 * fh)], outline=(255, 80, 80), width=2)
d.text((fx + 2, fy + int(0.185 * fh)), "B", fill=(255, 80, 80))
d.rectangle([fx + int(0.32 * fw), fy + int(0.56 * fh), fx + int(0.68 * fw), fy + int(0.86 * fh)], outline=(80, 180, 255), width=2)
d.text((fx + 2, fy + int(0.53 * fh)), "C", fill=(80, 180, 255))
d.rectangle([fx + int(0.36 * fw), fy + int(0.535 * fh), fx + int(0.56 * fw), fy + int(0.60 * fh)], outline=(255, 220, 0), width=2)
d.text((fx + int(0.575 * fw), fy + int(0.545 * fh)), "E", fill=(255, 220, 0))
out.save("/workspace/work/2026-12-07-cast-v2-audit/body_sheet.png")
print(out.size)
