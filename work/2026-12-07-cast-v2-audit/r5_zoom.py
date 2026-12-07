from PIL import Image, ImageDraw
def crop(p, box, h, label):
    im = Image.open(p).convert("RGB").crop(box)
    s = h / im.height
    return im.resize((max(1, int(im.width * s)), h), Image.LANCZOS)

tiles = [
    crop("/workspace/work/2026-12-07-cast-v2-audit/r5/h40.png", (471, 121, 905, 470), 340, "girl"),
    crop("/workspace/work/2026-12-07-cast-v2-audit/r5/h4.png", (563, 60, 790, 290), 340, "blonde"),
    crop("/workspace/work/2026-12-06-gta-sa-corner/stills/q_face.png", (166, 138, 334, 302), 340, "ours"),
]
pad = 20
W = sum(t.width for t in tiles) + pad * 4
out = Image.new("RGB", (W, 340 + 40), (24, 24, 26))
d = ImageDraw.Draw(out)
x = pad
for t, lbl in zip(tiles, ("ps2_refstyle5 girl", "ps2_refstyle5 blonde", "OURS")):
    d.text((x, 8), lbl, fill=(255, 255, 0))
    out.paste(t, (x, 28))
    x += t.width + pad
out.save("/workspace/work/2026-12-07-cast-v2-audit/face_target_sheet.png")
print(out.size)
