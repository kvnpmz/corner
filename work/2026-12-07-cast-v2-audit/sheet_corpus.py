"""Contact sheet of one video's frames, to locate the main character at several angles.

usage: python3 sheet_corpus.py PREFIX [N]
PREFIX is a filename prefix under the frames dir (e.g. ps2_refstyle-, ps2_refstyle4-).
"""
import glob
import os
import sys

from PIL import Image, ImageDraw

FR = "/workspace/work/2026-12-05-ps2-style/frames"
OUT = "/workspace/work/2026-12-07-cast-v2-audit"
pref = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
files = sorted(glob.glob(os.path.join(FR, pref + "*.png")))
step = max(1, len(files) // n)
sel = files[::step][:n]
cols, tw, th = 6, 200, 140
rows = (len(sel) + cols - 1) // cols
out = Image.new("RGB", (cols * tw, rows * (th + 14)), (22, 22, 24))
d = ImageDraw.Draw(out)
for i, p in enumerate(sel):
    im = Image.open(p).convert("RGB")
    im.thumbnail((tw - 8, th - 4), Image.LANCZOS)
    cx, cy = (i % cols) * tw + 4, (i // cols) * (th + 14) + 12
    out.paste(im, (cx, cy))
    d.text((cx, cy - 11), os.path.basename(p).replace(pref, "@").replace(".png", ""),
           fill=(255, 255, 0))
name = OUT + "/corpus_" + pref.replace("-", "") + ".png"
out.save(name)
print(name, out.size, "from", len(files), "frames")
