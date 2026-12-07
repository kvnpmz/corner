from PIL import Image, ImageDraw


def fit(p, box, h):
    im = Image.open(p).convert("RGB").crop(box)
    s = h / im.height
    return im.resize((max(1, int(im.width * s)), h), Image.LANCZOS)


H = 430
theirs = fit("/workspace/work/2026-12-07-cast-v2-audit/r5/h40.png", (471, 121, 905, 470), H)
ours = fit("/workspace/work/2026-12-07-cast-v2-audit/mf2/m360.png", (462, 512, 566, 606), H)

pad = 24
W = theirs.width + ours.width + pad * 3
out = Image.new("RGB", (W, H + 48), (24, 24, 26))
d = ImageDraw.Draw(out)
d.text((pad, 10), "THEIRS  (ps2_refstyle5)", fill=(255, 255, 0))
out.paste(theirs, (pad, 32))
d.text((theirs.width + pad * 2, 10), "OURS  (our film, same head size)", fill=(255, 255, 0))
out.paste(ours, (theirs.width + pad * 2, 32))
out.save("/workspace/work/2026-12-07-cast-v2-audit/ab.png")
print(out.size)
