"""Rerender the final meshes from close cameras at the key changes of pose."""

from PIL import Image, ImageDraw, ImageFont

from model import data, root
from render import build

# Film, frame, extra azimuth, label. Keep the whole shoulder line
# in alternate views to check the silhouette of the raised sleeve.
rows = [
    ("Ferry", 37, 98),
    ("Walk", 9, 52),
    ("Speech", 109, 154),
    ("Sitting down", 204, 218),
    ("At the table", 235, 248),
    ("Reach", 280, 306),
]
if __name__ == "__main__":
    folder = root / "proof" / "details"
    folder.mkdir(exist_ok=True, parents=True)
    font = ImageFont.truetype(str(data / "DejaVuSans-Bold.ttf"), 19)
    small = ImageFont.truetype(str(data / "DejaVuSans.ttf"), 18)
    sheet = Image.new("RGB", (1664, 6 * 453 + 16), "#13202a")
    draw = ImageDraw.Draw(sheet)
    for i, (label, f, g) in enumerate(rows):
        if i in (0, 1):
            render = build(864, studio=i > 0)
        for j, (frame, angle, wide) in enumerate([(f, 0, False), (g, -32, True), (g, 39, True)]):
            im = Image.fromarray(render(frame, close="wide" if wide else True, angle=angle))
            x, y = 16 + 550 * j, 16 + 453 * i
            crop = im.crop((0, 444, 864, 1092))
            crop.save(folder / f"{label}_{frame}_{angle}.png")
            sheet.paste(crop.resize((532, 399), Image.Resampling.LANCZOS), (x, y + 39))
            draw.text((x + 3, y + 3), label, font=font, fill="#efbb86")
            draw.text(
                (x + 529, y + 4),
                f"Frame {frame}    /    {angle:+d}°",
                font=small,
                fill="#fff5df",
                anchor="ra",
            )
    sheet.save(root / "Stella_v4_details.jpg", quality=95, subsampling=0)
