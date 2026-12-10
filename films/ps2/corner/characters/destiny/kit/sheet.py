"""Build the two comparison sheets from ref/reference.jpg and out/still.png."""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
ref = Image.open(os.path.join(ROOT, 'ref/reference.jpg')).convert('RGB')
ours = Image.open(os.path.join(ROOT, 'out/still.png')).convert('RGB')

sheet = Image.new('RGB', (1440, 1280), (20, 20, 20))
sheet.paste(ref, (0, 0)); sheet.paste(ours, (720, 0))
sheet.save(os.path.join(ROOT, 'out/compare.jpg'), quality=95)

rbox, obox, tile = (55, 175, 405, 690), (145, 325, 410, 720), (460, 690)
r = ref.crop(rbox).resize(tile, Image.LANCZOS)
o = ours.crop(obox).resize(tile, Image.LANCZOS)
m = Image.new('RGB', (920, 690), (20, 20, 20))
m.paste(r, (0, 0)); m.paste(o, (460, 0))
m.save(os.path.join(ROOT, 'out/compare_head.jpg'), quality=95)
print('ok')
