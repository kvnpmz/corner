"""The picture-shaped evidence: the palette sheet, the era side-by-side, the contact sheet."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
try:
    f10 = ImageFont.truetype(FONT, 15)
    f13 = ImageFont.truetype(FONT, 19)
    f20 = ImageFont.truetype(FONT, 28)
except OSError:
    f10 = f13 = f20 = None

frame = Image.open("final.png").convert("RGB")
A = np.asarray(frame).astype(int)

SAMPLES = [
    ("asphalt", "55524B", (980, 1010)),
    ("pavement", "9C9384", (1400, 830)),
    ("dry dirt", "B99A63", (1511, 829)),
    ("foliage", "4E6A33", (351, 377)),
    ("stucco", "D8C7A6", (1460, 380)),
    ("sky upper", "5C8FC4", (800, 120)),
    ("sky horizon", "C6D3D6", (900, 640)),
    ("skin", "8A5A3B", (512, 828)),
    ("shirt", "E4DFD2", (470, 790)),
    ("denim", "3F5675", (500, 960)),
]


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---- pal/palette.png: the frame with each sample marked, plus a measured swatch strip
W, H = frame.width, frame.height
SHEET_H = 150
sheet = Image.new("RGB", (W, H + SHEET_H), (24, 24, 24))
sheet.paste(frame, (0, 0))
d = ImageDraw.Draw(sheet)
for i, (name, hx, (x, y)) in enumerate(SAMPLES):
    d.rectangle([x - 6, y - 6, x + 6, y + 6], outline=(255, 0, 255), width=2)
    d.line([(x, y), (x + 18, y - 18)], fill=(255, 0, 255), width=1)
    d.text((x + 20, y - 30), "%d %s" % (i + 1, name), fill=(255, 0, 255), font=f10)
    cx = int((i + 0.5) * W / 10)
    d.rectangle([cx - 52, H + 8, cx - 22, H + 38], fill=hexrgb(hx), outline=(255, 255, 255))
    m = A[y - 4:y + 5, x - 4:x + 5].reshape(-1, 3).mean(axis=0).astype(int)
    d.rectangle([cx - 19, H + 8, cx + 11, H + 38], fill=tuple(int(v) for v in m), outline=(255, 255, 255))
    d.text((cx - 52, H + 44), "%d. %s" % (i + 1, name), fill=(230, 230, 230), font=f10)
    d.text((cx - 52, H + 62), "spec #%s" % hx, fill=(190, 190, 190), font=f10)
    d.text((cx - 52, H + 78), "shot #%02X%02X%02X" % tuple(int(v) for v in m), fill=(190, 190, 190), font=f10)
d.text((8, H + 100), "left of each pair: the spec's tone.  right: the 9x9 mean of the marked patch in final.png.",
       fill=(220, 220, 220), font=f10)
sheet.save("pal/palette.png")

# ---- era/compare-100.png: the reference frame and this frame side by side, 1:1
ref = Image.open("/workspace/work/2026-12-05-ps2-style/frames/ps2_refstyle4-7.43.png").convert("RGB")
TITLE = 44
canvas = Image.new("RGB", (ref.width + W + 24, max(ref.height, H) + TITLE + 12), (18, 18, 18))
canvas.paste(ref, (8, TITLE))
canvas.paste(frame, (ref.width + 16, TITLE))
d = ImageDraw.Draw(canvas)
d.text((8, 8), "REFERENCE  ps2_refstyle4-7.43.png  720x1280, 100 %", fill=(235, 235, 235), font=f13)
d.text((ref.width + 16, 8), "THIS FRAME  final.png  1600x1200, 100 %", fill=(235, 235, 235), font=f13)
canvas.save("era/compare-100.png")

# ---- evidence/contact-sheet.png
tiles = [
    ("final.png  (1600x1200, 100%)", "final.png", 1.0),
    ("crop/char-head-200", "crop/char-head-200.png", 1.0),
    ("crop/char-feet-200", "crop/char-feet-200.png", 1.0),
    ("crop/car-200", "crop/car-200.png", 1.0),
    ("crop/hud-200", "crop/hud-200.png", 1.0),
    ("crop/shadow-200", "crop/shadow-200.png", 1.0),
    ("crop/contact-200", "crop/contact-200.png", 1.0),
    ("crop/edge-200", "crop/edge-200.png", 1.0),
    ("crop/corner-200", "crop/corner-200.png", 1.0),
]
TW, TH = 520, 390
cols = 3
rows = (len(tiles) + cols - 1) // cols
cs = Image.new("RGB", (cols * TW + 16, rows * (TH + 30) + 16), (22, 22, 22))
d = ImageDraw.Draw(cs)
for i, (label, path, _) in enumerate(tiles):
    im = Image.open(path).convert("RGB")
    im.thumbnail((TW - 12, TH - 12))
    cx = (i % cols) * TW + 8
    cy = (i // cols) * (TH + 30) + 8
    cs.paste(im, (cx + (TW - im.width) // 2, cy))
    d.text((cx + 4, cy + TH - 4), label, fill=(225, 225, 225), font=f10)
cs.save("evidence/contact-sheet.png")
print("palette, compare, contact sheet written")
