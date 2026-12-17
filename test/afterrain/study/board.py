"""Workspace-only board. Run after decoding the two takes."""

from pathlib import Path
import sys
from PIL import Image, ImageDraw

import cv2 as cv

p = Path(__file__).resolve().parent
sys.path.insert(0, str(p.parent / "src"))
from compare import ink
from model import root


def still(name, f):
    cap = cv.VideoCapture(str(root / name))
    cap.set(cv.CAP_PROP_POS_FRAMES, f)
    ok, img = cap.read()
    cap.release()
    assert ok
    return Image.fromarray(cv.cvtColor(img, cv.COLOR_BGR2RGB))


def boards():
    wide = still("Stella.mp4", 37)
    close = still("Stella_Close.mp4", 102)
    wide.save(root / "Stella.png")
    close.save(root / "Stella_Close.png")
    b = Image.new("RGB", (1640, 1596), "#151a20")
    d = ImageDraw.Draw(b)
    ink(d, (39, 35), "STELLA     /     VISUAL STUDY", 19, True, "#edb984")
    ink(d, (39, 76), "Light, surfaces and expression", 43, True)
    ink(d, (39, 159), "01     The room and the figure", 24, True)
    for i, (source, who, what, crop) in enumerate(
        [
            ("f1.png", "fragtoons", "Cabin    /    1.20 s", None),
            ("f2.png", "fragtoons", "Courtyard    /    5.30 s", None),
            ("f5.png", "Amberlift", "Cedar Pass    /    0.50 s", None),
            (wide, "Stella", "Deck    /    1.23 s", None),
            ("boy.png", "proudly.jobless", "Classroom    /    6.55 s", (102, 170, 545, 687)),
            ("f3.png", "proudly.jobless", "Driver    /    12.50 s", (353, 300, 662, 661)),
            ("look.png", "Vespro", "Balcony    /    3.45 s", (119, 221, 464, 624)),
            (close, "Stella", "Portrait    /    3.40 s", (65, 108, 647, 787)),
        ]
    ):
        x = 39 + i % 4 * 395
        y = 208 if i < 4 else 1036
        img = Image.open(p / source) if isinstance(source, str) else source
        if crop:
            img = img.crop(crop)
        w, h = 376, 668 if i < 4 else 439
        b.paste(img.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        ink(d, (x, y + h + 14), who, 22, True)
        ink(d, (x, y + h + 47), what, 19, False, "#bdc4cc")
    ink(d, (39, 987), "02     Faces at a similar scale", 24, True)
    b.save(root / "Reference_sheet.jpg", quality=96, subsampling=0)


if __name__ == "__main__":
    boards()
