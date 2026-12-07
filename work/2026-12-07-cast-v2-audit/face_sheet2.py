"""Face comparison sheet, 300 px heads, no marks - just ours beside the reference.

Our head box was measured from the still (crown y=140, chin y=300 in q_face.png, head 160 px
tall, centred x 168..332). The reference's head box was measured the same way in 09.
"""
from PIL import Image, ImageDraw

def head(p, box, h):
    im = Image.open(p).convert("RGB").crop(box)
    s = h / im.height
    return im.resize((int(im.width * s), h), Image.LANCZOS)

BIG = 300
o = head("/workspace/work/2026-12-06-gta-sa-corner/stills/q_face.png", (166, 138, 334, 302), BIG)
r = head("/workspace/work/2026-12-06-gta-sa-refs/ref/frames/09-face-3q-closeup.png",
         (468, 120, 664, 310), BIG)
pad = 30
out = Image.new("RGB", (o.width + r.width + pad * 3, BIG + 56), (28, 28, 30))
d = ImageDraw.Draw(out)
d.text((pad, 10), "OURS", fill=(255, 255, 0))
out.paste(o, (pad, 30))
d.text((o.width + pad * 2, 10), "REFERENCE (frame 09)", fill=(255, 255, 0))
out.paste(r, (o.width + pad * 2, 30))
out.save("/workspace/work/2026-12-07-cast-v2-audit/face_sheet2.png")
print(out.size, o.size, r.size)
