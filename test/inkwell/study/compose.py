"""Side-by-side sheets with labels.

  python compose.py OUT.png HEIGHT "path[:x0,y0,x1,y1]=label" ...
  Crop boxes are fractions of the image. Every panel is scaled to HEIGHT.
"""
import sys

from PIL import Image, ImageDraw, ImageFont


def panel(spec, height):
    path, label = spec.split("=", 1) if "=" in spec else (spec, "")
    box = None
    if ":" in path:
        path, b = path.rsplit(":", 1)
        box = [float(v) for v in b.split(",")]
    im = Image.open(path).convert("RGB")
    if box:
        w, h = im.size
        im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    im = im.resize((max(1, round(im.width * height / im.height)), height), Image.LANCZOS)
    if label:
        d = ImageDraw.Draw(im)
        try:
            font = ImageFont.truetype("DejaVuSans-Bold.ttf", max(14, height // 28))
        except OSError:
            font = ImageFont.load_default()
        x0, y0, x1, y1 = d.textbbox((10, 8), label, font=font)
        d.rectangle((x0 - 5, y0 - 4, x1 + 5, y1 + 4), fill=(0, 0, 0))
        d.text((10, 8), label, fill=(255, 255, 255), font=font)
    return im


def main():
    out, height, specs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    ims = [panel(s, height) for s in specs]
    gap = 6
    sheet = Image.new("RGB", (sum(i.width for i in ims) + gap * (len(ims) - 1), height), (16, 16, 16))
    x = 0
    for im in ims:
        sheet.paste(im, (x, 0))
        x += im.width + gap
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
