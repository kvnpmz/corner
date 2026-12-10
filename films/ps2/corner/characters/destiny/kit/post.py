"""post.py - the refstyle6 finish: render small, enlarge with no smoothing, warm contrasty grade.

usage: python3 kit/post.py IN.png OUT.png [cell]
"""
import sys

import numpy as np
from PIL import Image, ImageEnhance

src, dst = sys.argv[1], sys.argv[2]
cell = int(sys.argv[3]) if len(sys.argv) > 3 else 3
im = Image.open(src).convert("RGB")
w, h = im.size
im = im.resize((w // cell, h // cell), Image.BILINEAR).resize((w, h), Image.NEAREST)
a = np.asarray(im).astype(np.float32) / 255
a = a * np.array([1.02, 1.0, 0.97])
C = float(sys.argv[4]) if len(sys.argv) > 4 else 1.12
a = np.clip((a - 0.5) * C + 0.5, 0, 1)
im = Image.fromarray((a * 255).astype(np.uint8))
im = ImageEnhance.Color(im).enhance(float(sys.argv[5]) if len(sys.argv) > 5 else 1.15)
import os, io
from PIL import ImageFilter
_b = float(os.environ.get("SOFTBLUR", "0"))
if _b > 0:
    im = im.filter(ImageFilter.GaussianBlur(_b))
_q = int(os.environ.get("SOFTJPEG", "0"))
if _q > 0:
    _io = io.BytesIO(); im.save(_io, "JPEG", quality=_q); _io.seek(0); im = Image.open(_io).convert("RGB")
im.save(dst)
