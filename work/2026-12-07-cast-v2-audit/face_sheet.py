"""Face comparison at DELIVERED size, with candidate faults boxed.

Left pair: our face and the reference's, each with the head 160 px tall (a 3x inspection zoom of
what the film shows).
Right pair: the same two at 70 px (shot 2's real head size).
Boxes on the left pair mark the four candidate faults, so "which of these is wrong" is a
look-at-the-picture question.
"""
import numpy as np
from PIL import Image, ImageDraw

OURS = "/workspace/work/2026-12-06-gta-sa-corner/stills/q_face.png"
OURS_BOX = (168, 128, 336, 336)          # crown .. under the chin
REF = "/workspace/work/2026-12-06-gta-sa-refs/ref/frames/09-face-3q-closeup.png"
REF_BOX = (470, 122, 660, 312)

def head(p, box, h):
    im = Image.open(p).convert("RGB").crop(box)
    s = h / im.height
    return im.resize((int(im.width * s), h), Image.LANCZOS)

BIG, SMALL = 160, 70
o_big, r_big = head(OURS, OURS_BOX, BIG), head(REF, REF_BOX, BIG)
o_sm, r_sm = head(OURS, OURS_BOX, SMALL), head(REF, REF_BOX, SMALL)

pad = 26
W = o_big.width + r_big.width + o_sm.width + r_sm.width + pad * 5
out = Image.new("RGB", (W, BIG + 70), (28, 28, 30))
d = ImageDraw.Draw(out)
x = pad
d.text((x, 8), "OURS  160px", fill=(255, 255, 0)); out.paste(o_big, (x, 26)); ox = x
d.text((x, BIG + 34), "ours 70px", fill=(160, 160, 160)); out.paste(o_sm, (x + 4, BIG + 46))
x += o_big.width + pad
d.text((x, 8), "REFERENCE  160px", fill=(255, 255, 0)); out.paste(r_big, (x, 26)); rx = x
d.text((x, BIG + 34), "ref 70px", fill=(160, 160, 160)); out.paste(r_sm, (x + 4, BIG + 46))
x += r_big.width + pad

# boxes on the OURS 160 px head: eye band, hairline, jaw, mouth
w, h = o_big.width, BIG
def bx(u0, v0, u1, v1, col, tag):
    d.rectangle([ox + int(u0 * w), 26 + int(v0 * h), ox + int(u1 * w), 26 + int(v1 * h)],
                outline=col, width=2)
    d.text((ox + int(u0 * w) + 2, 26 + int(v0 * h) - 12), tag, fill=col)
bx(0.24, 0.30, 0.78, 0.44, (255, 80, 80), "A eyes")
bx(0.16, 0.10, 0.84, 0.26, (0, 255, 128), "B hairline/forehead")
bx(0.10, 0.56, 0.90, 0.86, (80, 180, 255), "C jaw/cheek/chin")
bx(0.32, 0.78, 0.68, 0.90, (255, 220, 0), "D mouth")
out.save("/workspace/work/2026-12-07-cast-v2-audit/face_sheet.png")
print(out.size)
