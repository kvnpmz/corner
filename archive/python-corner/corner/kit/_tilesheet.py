import numpy as np
import sys
sys.path.insert(0, 'kit')
from PIL import Image
import textures as T
import os

out = 'tex/_tiles.png'
cols = 5
names = list(T.MANIFEST.keys())
cell = 256
rows = (len(names) + cols - 1) // cols
sheet = Image.new('RGB', (cols * cell, rows * cell), (20, 20, 20))
for i, n in enumerate(names):
    im = Image.open('tex/%s.png' % n).convert('RGB')
    tiled = Image.new('RGB', (512, 512))
    for dx in (0, 256):
        for dy in (0, 256):
            tiled.paste(im, (dx, dy))
    tiled = tiled.crop((128, 128, 128 + 256, 128 + 256))
    sheet.paste(tiled.resize((cell, cell), Image.NEAREST), ((i % cols) * cell, (i // cols) * cell))
sheet.save(out)
print(out, names)
