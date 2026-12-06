"""Draw a labelled 100 px grid over the frame so sample points can be picked and re-checked."""
import sys
from PIL import Image, ImageDraw

src, dst = sys.argv[1], sys.argv[2]
img = Image.open(src).convert("RGB").copy()
d = ImageDraw.Draw(img)
for x in range(0, img.width, 100):
    d.line([(x, 0), (x, img.height)], fill=(255, 0, 255), width=1)
    d.text((x + 2, 2), str(x), fill=(255, 0, 255))
for y in range(0, img.height, 100):
    d.line([(0, y), (img.width, y)], fill=(255, 0, 255), width=1)
    d.text((2, y + 2), str(y), fill=(255, 0, 255))
img.save(dst)
