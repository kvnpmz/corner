"""hero_face_spec.py - the numbers that define the target face, read off the hero in shot 01.

Everything is normalised to HEAD HEIGHT, so the same numbers can be applied to our mesh whatever
size it is drawn at. Landmarks are picked from the picture and printed, so each can be checked:

  hairline    where hair meets forehead, as a fraction of head height from the crown
  brow        the darkest band, and its height
  eye         eye centre height, eye width, and the eye's darkest value vs the cheek's
  nose        nose base height, and nose width against eye spacing
  mouth       mouth line height, mouth width
  beard       the jaw band's value against the cheek's (a beard is a value, not a texture)
  hairstyle   the hair mass's silhouette: how far it stands off the skull at the sides, and
              whether its outline is faceted (many straight segments) or smooth
"""
import numpy as np
from PIL import Image

P = "/workspace/work/2026-12-07-cast-v2-audit/ref_shot01.png"
a = np.asarray(Image.open(P).convert("RGB")).astype(np.float32)
lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]

# head box, read off the picture: crown of hair, chin under the beard
CX, CY0, CY1 = 352, 138, 470
X0, X1 = 200, 508
H = CY1 - CY0
box = lum[CY0:CY1, X0:X1]
print("head box %dx%d px, head height %d px" % (X1 - X0, H, H))

rows = box.mean(axis=1)
# hairline: first row below the crown where the row mean jumps by > 12 % (dark hair -> lit skin)
jump = np.diff(rows) / np.maximum(rows[:-1], 1)
hairline = int(np.argmax(jump[: int(0.45 * H)]))
print("  hairline      %.3f of head height from the crown  (row %d)" % (hairline / H, hairline))

# brow: darkest 6 % band between hairline and half height
mid = box[hairline:int(0.55 * H)]
bm = mid.mean(axis=1)
brow = hairline + int(np.argmin(bm))
print("  brow centre   %.3f   (band mean L %.0f)" % (brow / H, bm.min()))

# eye: the darkest small run 3-12 % below the brow
eb0, eb1 = brow + int(0.02 * H), brow + int(0.10 * H)
eyeband = box[eb0:eb1]
er = eyeband.mean(axis=1)
eye_y = eb0 + int(np.argmin(er))
eyesl = eyeband.min(axis=1)
print("  eye line      %.3f of head height  (eye L %.0f)" % (eye_y / H, eyeband.min()))

cheek = box[int(0.55 * H):int(0.70 * H), int(0.10 * X1):int(0.30 * X1)]
print("  cheek L       %.0f   -> eye/cheek contrast %.2f" % (cheek.mean(), eyeband.min() / cheek.mean()))

jaw = box[int(0.78 * H):int(0.92 * H)]
rawl = box[int(0.30 * H):int(0.45 * H)]
print("  jaw/beard L   %.0f   forehead L %.0f   -> jaw shadow %.0f" % (jaw.mean(), rawl.mean(), rawl.mean() - jaw.mean()))

# hair mass: at the widest hair row, how far the hair extends beyond the face's widest row
dark = box < 55
face = box > 70
hair_rows = [y for y in range(int(0.02 * H), hairline + 10) if dark[y].sum() > 20]
if hair_rows:
    y = hair_rows[len(hair_rows) // 2]
    hx = np.nonzero(dark[y])[0]
    print("  hair at row %.2f: x %d..%d  (width %d px, %.2f head widths)"
          % (y / H, hx.min(), hx.max(), hx.max() - hx.min(), (hx.max() - hx.min()) / H))
# silhouette faceting: count straight runs down the hair's outer edge
edge = []
for y in range(int(0.02 * H), hairline + 8):
    xs = np.nonzero(dark[y])[0]
    if len(xs):
        edge.append(xs.min())
edge = np.array(edge)
if len(edge) > 8:
    d = np.diff(edge)
    segs = 1 + int((np.abs(np.diff(d)) > 0).sum())
    print("  hair edge: %d rows, %d direction changes -> %s silhouette"
          % (len(edge), segs, "FACETED" if segs < len(edge) * 0.35 else "smooth"))
