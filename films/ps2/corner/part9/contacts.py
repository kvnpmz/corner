"""Three uncut inspections of the reverse, high and hero sides of the grip."""

import play as p
from PIL import Image

w = 324
p.setup(w, 4)
p.data()
sheet = Image.new("RGB", (w * 5, 3 * 360))
for n, offset in enumerate([7, 14, 21, 27, 33]):
    f = p.start["give"] + offset
    item = p.positions(f, p.rows_at(f))[0]
    for j, r in enumerate([[0.03, 0.113, -0.607], [0.03, 0.092, 0.63], [0, 0.626, -0.135]]):
        im = p.render(f, (item + r, item, 44))
        sheet.paste(im.crop((0, 108, w, 468)), (w * n, 360 * j))
sheet.save("out/part9/comparisons/grip.png")
sheet = Image.new("RGB", (w * 4, 2 * 576))
for n, f in enumerate([46, 54, 62, 70]):
    root, foot = p.step("M", f)
    for j, r in enumerate([[0, 0.12, 2.53], [-2.8, 0.16, 0.28]]):
        t = root + [0, 0.915, 0]
        sheet.paste(p.render(f, (t + r, t, 44), hide="AF"), (w * n, 576 * j))
sheet.save("out/part9/comparisons/stride.jpg", quality=96)
