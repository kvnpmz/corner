"""Side-by-side of our figure and the reference's ONLY full figure (04, the man by the car),
both normalised to the same crown->sole height, and measured.

What is compared is proportion, so the numbers are ratios: head height, shoulder width, leg
length, arm length - each as a fraction of the figure's own height. That is scale-free, so a
620 px preview and a 555 px reference frame compare.
"""
import numpy as np
from PIL import Image

# ---- ours: isolate from the flat preview background
a = np.asarray(Image.open("/workspace/work/2026-12-07-cast-v2-audit/pv_full_big.png").convert("RGB")).astype(np.int16)
fg = np.abs(a - np.array([40, 43, 45], np.int16)).max(axis=2) > 12
ys, xs = np.nonzero(fg)
our = Image.open("/workspace/work/2026-12-07-cast-v2-audit/pv_full_big.png").convert("RGB").crop(
    (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

# ---- reference: the standing man in 04, cropped to his crown and sole
r = Image.open("/workspace/work/2026-12-06-gta-sa-refs/ref/frames/04-dusk-street-car-figure.png").convert("RGB")
print("ref frame", r.size)
r.crop((980, 180, 1320, 790)).save("/workspace/work/2026-12-07-cast-v2-audit/ref04_crop.png")

TH = 560
def fit(im):
    s = TH / im.height
    return im.resize((max(1, int(im.width * s)), TH), Image.LANCZOS)
o = fit(our)
print("our figure box", our.size, "->", o.size)
