"""Side-by-side: my frame | reference frame(s), same height; optional 2x crops.
usage: python compare.py OUT.jpg MINE.png REF.png [REF2.png] [--crop x,y,w,h --refcrop x,y,w,h]
"""
import sys
from PIL import Image

args = sys.argv[1:]
out = args.pop(0)
crop = refcrop = None
if "--crop" in args:
    i = args.index("--crop"); crop = tuple(int(v) for v in args[i + 1].split(",")); del args[i:i + 2]
if "--refcrop" in args:
    i = args.index("--refcrop"); refcrop = tuple(int(v) for v in args[i + 1].split(",")); del args[i:i + 2]
ims = [Image.open(p).convert("RGB").resize((720, 1280)) for p in args]
if crop:
    x, y, w, h = crop
    a = ims[0].crop((x, y, x + w, y + h)).resize((w * 2, h * 2), Image.NEAREST)
    rx, ry, rw, rh = refcrop or crop
    b = ims[1].crop((rx, ry, rx + rw, ry + rh)).resize((w * 2, h * 2), Image.NEAREST)
    M = Image.new("RGB", (w * 4 + 8, h * 2), (255, 255, 255))
    M.paste(a, (0, 0)); M.paste(b, (w * 2 + 8, 0))
else:
    M = Image.new("RGB", (720 * len(ims) + 8 * (len(ims) - 1), 1280), (255, 255, 255))
    for k, im in enumerate(ims):
        M.paste(im, (k * 728, 0))
M.save(out, quality=90)
