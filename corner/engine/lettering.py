"""Words on signs, paper and phone screens: write on a flat picture, then hang it in the set.

    def maps():
        return {"bank": lettering.sign("FIRST NATIONAL", 1056, 188, "372331", "ffda8a", border="e6bf80", serif=True).grain(3)}

    lettering.hang(m, "bank", 2.6, .46, [0, 2.4, .5])    # in the set or on a prop

Page is an empty picture for anything with more on it. studio.scene takes maps, your own stage calls scope.map(name, picture).
"""
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont

from gestures import require

PLAIN = Path(__file__).resolve().parent / "fonts/Inter-Bold.ttf"
SERIF = Path("library/cast/DejaVuSerif-Bold.ttf")
SMALLEST = 8


@lru_cache(maxsize=256)
def font(size, serif=False):
    """The series' bold lettering at a size in pixels, plain or with serifs."""
    return ImageFont.truetype(str(SERIF if serif else PLAIN), size)


def ink(color):
    """A color the way Pillow wants it, from the same six digits that meshes use. Names and tuples pass through."""
    hexed = isinstance(color, str) and len(color) == 6 and all(c in "0123456789abcdefABCDEF" for c in color)
    return "#" + color if hexed else color


@lru_cache(maxsize=512)
def _drawable(letter, serif):
    face = font(48, serif)
    return letter.isspace() or bytes(face.getmask(letter)) != bytes(face.getmask("\uffff"))


class Page:
    """One picture to write on. image is the picture and draw is Pillow's pen for lines, boxes and circles.

    Places count pixels from the top left. Text that would run off the page is refused, so nothing gets cut off unseen.
    """

    def __init__(self, width, height, paper="fff8ea"):
        self.image = Image.new("RGB", (width, height), ink(paper))
        self.draw = ImageDraw.Draw(self.image)

    def _measure(self, words, size, serif, anchor="lt"):
        layout = dict(font=font(size, serif), align={"l": "left", "m": "center", "r": "right"}[anchor[0]])
        if "\n" not in words:
            layout["anchor"] = anchor
            return self.draw.textbbox((0, 0), words, **layout), layout
        # Pillow has fewer anchors for several lines, so place those by their own box.
        a, b, c, d = self.draw.textbbox((0, 0), words, **layout)
        x = {"l": a, "m": (a + c) / 2, "r": c}[anchor[0]]
        y = {"t": b, "m": (b + d) / 2, "b": d}.get(anchor[1], b)
        layout["shift"] = (-x, -y)
        return (a - x, b - y, c - x, d - y), layout

    def _inked(self, words, size, serif):
        """The box of the ink alone, without the air a font keeps around its letters."""
        (a, b, c, d), layout = self._measure(words, size, serif)
        (dx, dy), tile = layout.pop("shift", (0, 0)), Image.new("L", (int(c - a) + 8, int(d - b) + 8))
        ImageDraw.Draw(tile).text((4 - a + dx, 4 - b + dy), words, fill=255, **layout)
        left, top, right, bottom = tile.getbbox()
        return left - 4 + a, top - 4 + b, right - 4 + a, bottom - 4 + b

    def text(self, words, x, y, color, size, *, width=None, anchor="mm", serif=False):
        """Write words at a place, in a letter size in pixels. With width they shrink until they fit it. Returns their box.

        anchor is Pillow's, such as mm for centered on the place, lm to start there and rm to end there.
        """
        for letter in words:
            require(_drawable(letter, serif), words, f"the font has no {letter!r}, draw it or choose another word")
        while True:
            box, layout = self._measure(words, size, serif, anchor)
            if width is None or box[2] - box[0] <= width:
                break
            require(size > SMALLEST, words, f"does not fit into {width} pixels at any size, shorten it")
            size = max(SMALLEST, min(size - 1, int(size * width / (box[2] - box[0]))))
        dx, dy = layout.pop("shift", (0, 0))
        left, top, right, bottom = box[0] + x, box[1] + y, box[2] + x, box[3] + y
        over = max(-left, -top, right - self.image.width, bottom - self.image.height)
        require(over <= 0, words, f"runs {over:.0f} pixels off the page, move it, make it smaller or give a width")
        self.draw.text((x + dx, y + dy), words, fill=ink(color), **layout)
        return left, top, right, bottom

    def fit(self, words, box, color, *, serif=False):
        """Write words as large as they fit into a box (left, top, right, bottom), centered on the ink. Returns the size."""
        left, top, right, bottom = box
        low, high = SMALLEST, max(SMALLEST + 1, 2 * int(bottom - top))
        while high - low > 1:
            size = (low + high) // 2
            a, b, c, d = self._inked(words, size, serif)
            low, high = (size, high) if c - a <= right - left and d - b <= bottom - top else (low, size)
        a, b, c, d = self._inked(words, low, serif)
        require(c - a <= right - left and d - b <= bottom - top, words, "does not fit into its box at any size, shorten it")
        self.text(words, (left + right - c - a) / 2, (top + bottom - d - b) / 2, color, low, anchor="lt", serif=serif)
        return low

    def status(self, color, time="", y=None):
        """The top row of a phone: signal bars, a full battery and the time if you give one. y is the middle of the row."""
        s, pen = self.image.width / 680, self.draw
        y = 42 * s if y is None else y
        for i in range(4):
            pen.rectangle((s * (510 + 12 * i), y + s * (7 - 6 * i), s * (516 + 12 * i), y + s * 13), fill=ink(color))
        pen.rounded_rectangle((s * 579, y - s * 14, s * 635, y + s * 12), 5 * s, outline=ink(color), width=max(1, round(4 * s)))
        for left, top, right, bottom in ((585, 8, 620, 6), (638, 7, 641, 5)):
            pen.rectangle((s * left, y - s * top, s * right, y + s * bottom), fill=ink(color))
        if time:
            self.text(time, 40 * s, y, color, max(SMALLEST, round(32 * s)), anchor="lm")

    def grain(self, seed, amount=.035):
        """The picture for scope.map, with the tooth of paper and a faint wash so that it doesn't look like a screenshot."""
        rng, (w, h) = np.random.default_rng(seed), self.image.size
        fine = rng.normal(0, 1, (h // 3 + 1, w // 3 + 1)).repeat(3, 0).repeat(3, 1)[:h, :w]
        patch = max(60, max(w, h) // 8)
        wide = Image.fromarray(rng.normal(0, 1, (h // patch + 2, w // patch + 2)).astype("f")).resize((w, h), Image.Resampling.BICUBIC)
        tooth = 1 + amount * fine + .7 * amount * np.asarray(wide)
        return np.clip(np.asarray(self.image) / 255 * tooth[:, :, None], 0, 1)


def sign(words, width, height, paper, color, *, border=None, serif=False):
    """A finished sign, poster, label or plaque as a Page: the words as large as they fit and, if you give its color, a double border.

    Light letters get a soft drop shadow.
    """
    page, unit = Page(width, height, paper), min(width, height)
    ground = page.image.getpixel((0, 0))
    dark = tuple(v * 2 // 5 for v in ground)
    if border:
        faded = tuple((3 * a + b) // 4 for a, b in zip(ImageColor.getrgb(ink(border)), dark))
        for edge, thick, shade in ((.03, .018, ink(border)), (.065, .006, faded)):
            e = max(1, round(edge * unit))
            page.draw.rectangle((e, e, width - 1 - e, height - 1 - e), outline=shade, width=max(1, round(thick * unit)))
    box, drop = (.26 * unit, .17 * unit, width - .26 * unit, height - .17 * unit), max(1, round(.018 * unit))
    if sum(ImageColor.getrgb(ink(color))) > sum(ground):
        page.fit(words, [v + drop * (1, 1.6)[i % 2] for i, v in enumerate(box)], dark, serif=serif)
    page.fit(words, box, color, serif=serif)
    return page


def hang(mesh, name, width, height, at=(0, 0, 0), *, back=False, spec=0):
    """Put a stored picture on a flat panel around at, in metres. It faces +Z, or -Z with back, as a phone screen in a hand does."""
    x, y, z = at
    w, h = width / 2 * (-1 if back else 1), height / 2
    mesh.quad([[x - w, y - h, z], [x + w, y - h, z], [x + w, y + h, z], [x - w, y + h, z]], "ffffff", name, spec=spec)
