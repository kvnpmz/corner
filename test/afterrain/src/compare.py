"""Matched controls, independent of render sequence or clip playback."""

from PIL import Image, ImageDraw, ImageFont
import cv2 as cv
from render import build
from model import root, data
import os


def font(n, bold=False):
    return ImageFont.truetype(str(data / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), n)


def ink(draw, xy, msg, n, bold=False, fill="#f2e8d9"):
    draw.text(xy, msg, fill=fill, font=font(n, bold), anchor="lt")


def controls():
    os.environ.pop("CLOSE", None)
    draw = build(1080)
    dst = root / "matched"
    dst.mkdir(exist_ok=True)
    for f in (37, 98):
        board = Image.new("RGB", (1252, 1576), "#161b21")
        d = ImageDraw.Draw(board)
        ink(d, (42, 34), "STELLA     /     FRAME  %03d" % f, 20, True, "#e5ac74")
        ink(d, (42, 75), "One pose, four treatments", 43, True)
        ink(d, (42, 139), "Compare the artwork across each row and the lighting down each column.", 23)
        for i, mode in enumerate((1, 2, 3, 0)):
            x, y = 42 + (i % 2) * 592, 202 + i // 2 * 682
            image = Image.fromarray(cv.resize(draw(f, mode), (720, 1280), interpolation=cv.INTER_AREA))
            image.save(dst / f"{f}_{mode}.png")
            area = (32, 258, 606, 872) if f == 37 else (26, 249, 600, 863)
            board.paste(image.crop(area), (x, y))
            label = "Vespro swatches" if i % 2 == 0 else "Stella artwork"
            light = "directional light" if i < 2 else "broad light"
            ink(d, (x, y + 630), label, 21, True)
            ink(d, (x + 272, y + 630), light, 21, False, "#c3cfd7")
        board.save(root / ("Light_and_paint_%03d.jpg" % f), quality=96, subsampling=0)


if __name__ == "__main__":
    controls()
