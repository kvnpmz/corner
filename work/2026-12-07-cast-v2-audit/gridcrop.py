import sys

from PIL import Image, ImageDraw

p, x0, y0, x1, y1, out, step = sys.argv[1], *[int(v) for v in sys.argv[2:6]], sys.argv[6], int(sys.argv[7])
im = Image.open(p).convert("RGB").crop((x0, y0, x1, y1))
s = max(1, min(6, 900 // max(1, im.width)))
im = im.resize((im.width * s, im.height * s), Image.NEAREST)
d = ImageDraw.Draw(im)
for y in range(y0, y1, step):
    yy = (y - y0) * s
    d.line([(0, yy), (18, yy)], fill=(255, 0, 0))
    d.text((20, yy - 4), str(y), fill=(255, 255, 0))
for x in range(x0, x1, step * 2):
    xx = (x - x0) * s
    d.line([(xx, 0), (xx, 8)], fill=(0, 255, 255))
im.save(out)
print(out, im.size)
