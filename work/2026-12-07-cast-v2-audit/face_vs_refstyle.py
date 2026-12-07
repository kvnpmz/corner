"""Ours vs the ps2_refstyle face from shot 01, both at 320 px of head.

The reference head box was found from the picture: crown at the top of the hair (~y 140 in the
720x1280 shot), chin at the beard's bottom edge (~y 470), so 330 px of head - a close-up, bigger
than anything our film shows, which is itself part of the finding.
"""
from PIL import Image, ImageDraw

def head(p, box, h):
    im = Image.open(p).convert("RGB").crop(box)
    s = h / im.height
    return im.resize((max(1, int(im.width * s)), h), Image.LANCZOS)

BIG = 320
o = head("/workspace/work/2026-12-06-gta-sa-corner/stills/q_face.png", (166, 138, 334, 302), BIG)
r = head("/workspace/work/2026-12-07-cast-v2-audit/ref_shot01.png", (188, 140, 508, 480), BIG)
pad = 26
out = Image.new("RGB", (o.width + r.width + pad * 3, BIG + 52), (26, 26, 28))
d = ImageDraw.Draw(out)
d.text((pad, 9), "OURS  (q_face)", fill=(255, 255, 0)); out.paste(o, (pad, 28))
d.text((o.width + pad * 2, 9), "ps2_refstyle4 shot 01", fill=(255, 255, 0))
out.paste(r, (o.width + pad * 2, 28))
out.save("/workspace/work/2026-12-07-cast-v2-audit/face_vs_refstyle.png")
print(out.size, o.size, r.size)
