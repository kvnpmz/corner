"""print.py - the tee's chest print, low-res on purpose, as media/tee_print.png"""
from PIL import Image, ImageDraw, ImageFont
W, H = 128, 64
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
f = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 22)
for i, t in enumerate(["NO PLANS", "TODAY"]):
    w = d.textlength(t, font=f)
    d.text(((W - w) / 2, 4 + i * 28), t, font=f, fill=(168, 166, 162, 255))
im.resize((W * 4, H * 4), Image.NEAREST).save("media/tee_print.png")
