"""Contact sheet of ps2_refstyle5: every sampled frame, numbered, so the scenes with the three
characters can be located by eye and then pulled at full resolution."""
import glob
import os

from PIL import Image, ImageDraw

files = sorted(glob.glob("/workspace/work/2026-12-07-cast-v2-audit/r5/f*.png"))
cols, tw, th = 6, 200, 150
rows = (len(files) + cols - 1) // cols
out = Image.new("RGB", (cols * tw, rows * (th + 16)), (20, 20, 22))
d = ImageDraw.Draw(out)
for i, p in enumerate(files):
    im = Image.open(p).convert("RGB")
    im.thumbnail((tw - 8, th - 4), Image.LANCZOS)
    cx, cy = (i % cols) * tw + 4, (i // cols) * (th + 16) + 14
    out.paste(im, (cx, cy))
    d.text((cx, cy - 12), "@%ds" % (int(os.path.basename(p)[1:4]) * 2), fill=(255, 255, 0))
out.save("/workspace/work/2026-12-07-cast-v2-audit/grid5.png")
print(out.size, len(files))
