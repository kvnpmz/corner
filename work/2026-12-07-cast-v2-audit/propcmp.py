"""Body comparison sheet: our figure and the reference's, both normalised to the same height.

Our figure: rendered from media/cast/carl.glb at the preview's "full" framing.
Reference: the man in 03-street-dialogue-day (backlit, so silhouette only) and 09 (front-lit,
torso visible). Both are scaled so crown->sole is the same number of pixels, which is the only
way to compare proportions.
"""
import numpy as np
from PIL import Image

# our figure, isolated from the preview background by luminance difference
a = np.asarray(Image.open("/workspace/work/2026-12-07-cast-v2-audit/pv_full_big.png").convert("RGB")).astype(np.int16)
bg = np.array([40, 43, 45], np.int16)
fg = np.abs(a - bg).max(axis=2) > 12
ys, xs = np.nonzero(fg)
our = Image.open("/workspace/work/2026-12-07-cast-v2-audit/pv_full_big.png").convert("RGB").crop(
    (xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5))
print("our crop", our.size)

# reference: 09 close-up torso + legs are cropped, so use 03's standing figure
r = Image.open("/workspace/work/2026-12-06-gta-sa-refs/ref/frames/03-street-dialogue-day.png").convert("RGB")
ref = r.crop((880, 385, 1080, 700))
print("ref crop", ref.size)

TH = 620
def fit(im):
    s = TH / im.height
    return im.resize((max(1, int(im.width * s)), TH), Image.LANCZOS)

o, rf = fit(our), fit(ref)
out = Image.new("RGB", (o.width + rf.width + 40, TH + 30), (24, 24, 26))
out.paste(o, (10, 20))
out.paste(rf, (o.width + 30, 20))
out.save("/workspace/work/2026-12-07-cast-v2-audit/propcmp.png")
print("saved", out.size, "ours", o.size, "ref", rf.size)
