from PIL import Image, ImageDraw
names = ["04-dusk-street-car-figure", "05-street-wide-dusk", "07-alley-shadow-backlight", "12-street-dawn-empty"]
tiles = []
for n in names:
    im = Image.open("/workspace/work/2026-12-06-gta-sa-refs/ref/frames/%s.png" % n).convert("RGB")
    im.thumbnail((640, 400), Image.LANCZOS)
    tiles.append((n, im))
W = 660
H = sum(t.height + 18 for _, t in tiles) + 10
out = Image.new("RGB", (W, H), (20, 20, 22))
d = ImageDraw.Draw(out)
y = 6
for n, t in tiles:
    d.text((6, y), n, fill=(255, 255, 0))
    y += 16
    out.paste(t, (8, y))
    y += t.height + 2
out.save("/workspace/work/2026-12-07-cast-v2-audit/reftiles.png")
print(out.size)
