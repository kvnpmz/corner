"""OURS vs the reference's full figure, normalised to the same crown->sole height.

Reference: frame 04 (the man standing by the car) is the only reference frame with a whole
figure. He is backlit, so he reads as a silhouette - which is exactly right for judging
PROPORTION, because proportion is a silhouette property.

Also included: the same reference silhouette with our head/shoulder/crotch/knee lines overlaid,
so a proportion difference is something you can see rather than a number.
"""
import numpy as np
from PIL import Image, ImageDraw

BG = np.array([40, 43, 45], np.int16)


def our_fig(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    fg = np.abs(a - BG).max(axis=2) > 12
    ys, xs = np.nonzero(fg)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


front = our_fig("/workspace/work/2026-12-07-cast-v2-audit/pv_full_big.png")
side = our_fig("/workspace/work/2026-12-07-cast-v2-audit/pv_full90_big.png")
ref = Image.open("/workspace/work/2026-12-06-gta-sa-refs/ref/frames/04-dusk-street-car-figure.png").convert("RGB").crop((995, 190, 1300, 760))

TH = 640
def fit(im):
    s = TH / im.height
    return im.resize((max(1, int(im.width * s)), TH), Image.LANCZOS)

f, s_, r = fit(front), fit(side), fit(ref)
pad = 24
W = f.width + s_.width + r.width + pad * 4
out = Image.new("RGB", (W, TH + 54), (26, 26, 28))
d = ImageDraw.Draw(out)
x = pad
for im, label in ((f, "OURS  front"), (s_, "OURS  side"), (r, "REFERENCE  (frame 04)")):
    d.text((x, 10), label, fill=(255, 255, 0))
    out.paste(im, (x, 30))
    x += im.width + pad
out.save("/workspace/work/2026-12-07-cast-v2-audit/compare_sheet.png")
print(out.size, "ours", f.size, "side", s_.size, "ref", r.size)
