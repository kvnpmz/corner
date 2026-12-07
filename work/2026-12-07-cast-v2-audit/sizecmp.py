from PIL import Image, ImageDraw
im = Image.open("/workspace/work/2026-12-07-cast-v2-audit/mf/m360.png").convert("RGB")
# 1:1 crop of the head, as the film delivers it
a = im.crop((330, 490, 430, 590))
# 3x zoom of the same crop
b = a.resize((300, 300), Image.NEAREST)
out = Image.new("RGB", (440, 330), (30, 30, 32))
out.paste(a, (10, 20))
out.paste(b, (130, 20))
d = ImageDraw.Draw(out)
d.text((10, 4), "1:1 as delivered (100 px)", fill=(255, 255, 0))
d.text((130, 4), "3x zoom (300 px)", fill=(255, 255, 0))
out.save("/workspace/work/2026-12-07-cast-v2-audit/sizecmp.png")
