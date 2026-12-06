"""The named 200 % crops and the 100 % stills, all cut from the master final.png.

Each crop is magnified with nearest neighbour: what is written out is the master's own
pixels, so the 2x upscale's softness (or its absence) is visible, not resampled away.
"""
import json
import numpy as np
from PIL import Image, ImageDraw

src = Image.open("final.png").convert("RGB")
A = np.asarray(src)

CROPS = {
    "crop/char-head-200.png": (392, 614, 176, 176),
    "crop/char-feet-200.png": (392, 1050, 208, 156),
    "crop/car-200.png": (966, 622, 320, 250),
    "crop/shadow-200.png": (470, 1024, 300, 190),
    "crop/contact-200.png": (120, 880, 400, 250),
    "crop/hud-200.png": (0, 952, 300, 248),
    "crop/corner-200.png": (1380, 980, 220, 220),
    "crop/edge-200.png": (596, 392, 200, 150),
    "stills/set-100.png": (0, 0, 1600, 1200),
    "stills/char-100.png": (330, 600, 300, 600),
    "stills/car-100.png": (940, 600, 360, 280),
}

for path, (x, y, w, h) in CROPS.items():
    box = (x, y, min(x + w, src.width), min(y + h, src.height))
    c = src.crop(box)
    if "200" in path:
        c = c.resize((c.width * 2, c.height * 2), Image.NEAREST)
    c.save(path)

# cam-measure.png: the frame with the measured rows and the character's mask box drawn on it
import subprocess

mask = np.asarray(Image.open("out/charmask.png").convert("L"))
ys, xs = np.nonzero(mask > 40)
box = (int(xs.min()) * 2, int(ys.min()) * 2, (int(xs.max()) + 1) * 2, (int(ys.max()) + 1) * 2)
img = src.copy()
d = ImageDraw.Draw(img)
d.rectangle(box, outline=(255, 0, 255), width=2)
d.line([(0, box[1]), (img.width, box[1])], fill=(0, 255, 255), width=1)  # head row 646
d.line([(0, box[3]), (img.width, box[3])], fill=(0, 255, 255), width=1)  # feet row 1144
d.line([(0, 660), (img.width, 660)], fill=(255, 255, 0), width=1)  # horizon row
for x in range(0, img.width, 100):
    d.line([(x, 0), (x, 8)], fill=(255, 0, 255), width=1)
d.text((6, box[1] - 14), "head row %d (%.1f%%)" % (box[1], 100 * box[1] / 1200), fill=(0, 255, 255))
d.text((6, box[3] + 4), "feet row %d (%.1f%%)" % (box[3], 100 * box[3] / 1200), fill=(0, 255, 255))
d.text((6, 644), "horizon row 660 (55.0%)", fill=(255, 255, 0))
d.text((box[2] + 6, box[1] + 6), "character bbox %d..%d px (%.1f%% of height)" % (box[3] - box[1], 0, 100 * (box[3] - box[1]) / 1200), fill=(255, 0, 255))
img.save("crop/cam-measure.png")

json.dump({"character_box_1600": box}, open("evidence/cam_box.json", "w"), indent=1)
print("crops written")
