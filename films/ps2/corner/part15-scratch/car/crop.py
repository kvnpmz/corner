"""Crop and zoom a render or photo for close inspection: crop.py src x0 y0 x1 y1 scale out."""
import sys

from PIL import Image

src, x0, y0, x1, y1, scale, out = sys.argv[1:]
im = Image.open(src)
box = im.crop((int(x0), int(y0), int(x1), int(y1)))
box = box.resize((int(box.width * float(scale)), int(box.height * float(scale))), Image.LANCZOS)
box.save(out)
print("saved", out, box.size)
