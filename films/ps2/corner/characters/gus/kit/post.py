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
a = np.clip((a - 0.5) * 1.12 + 0.5, 0, 1)
im = Image.fromarray((a * 255).astype(np.uint8))
im = ImageEnhance.Color(im).enhance(1.15)
im.save(dst)
