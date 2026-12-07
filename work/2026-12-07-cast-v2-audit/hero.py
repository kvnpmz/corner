"""Hero-face sheet: the main character of ps2_refstyle at every frame where he is visible big.

Frames picked from corpus_ps2_refstyle.png: 24.7, 24.9, 25.0, 26.0, 26.67, 27.0, 27.07, and the
close-up 18.0 (his back/torso), 28.0 (group). Crops are chosen by hand per frame so the head
fills the tile; the crop box is printed so it can be re-checked.
"""
import os

from PIL import Image, ImageDraw

FR = "/workspace/work/2026-12-05-ps2-style/frames/ps2_refstyle-%s.png"
OUT = "/workspace/work/2026-12-07-cast-v2-audit/hero_tiles/"
os.makedirs(OUT, exist_ok=True)

# (time, box) - boxes read off the 720x1280 frames
PICKS = [
    ("24.70", (250, 700, 470, 900)),
    ("24.90", (250, 690, 470, 890)),
    ("25.00", (250, 690, 470, 890)),
    ("26.00", (230, 700, 470, 900)),
    ("26.67", (230, 720, 480, 930)),
    ("27.00", (230, 690, 480, 900)),
    ("27.07", (230, 690, 490, 910)),
    ("27.20", (230, 700, 470, 900)),
]
tiles = []
for t, box in PICKS:
    p = FR % t
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert("RGB").crop(box)
    im = im.resize((300, int(300 * im.height / im.width)), Image.LANCZOS)
    tiles.append((t, im))

cols = 4
tw = 310
th = max(t.height for _, t in tiles) + 18
rows = (len(tiles) + cols - 1) // cols
out = Image.new("RGB", (cols * tw, rows * th), (20, 20, 22))
d = ImageDraw.Draw(out)
for i, (t, im) in enumerate(tiles):
    cx, cy = (i % cols) * tw + 5, (i // cols) * th + 16
    out.paste(im, (cx, cy))
    d.text((cx, cy - 12), "t=" + t, fill=(255, 255, 0))
out.save("/workspace/work/2026-12-07-cast-v2-audit/hero_sheet.png")
print(out.size, len(tiles))
