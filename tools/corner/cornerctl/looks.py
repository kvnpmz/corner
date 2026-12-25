"""Choose pictures and lay them out on one sheet. The finished movie and the live scene share this.

An agent pays for the pixels of a picture on every later step, so a sheet stays within BOX unless it is asked
to be wide. The source of the pictures is a function, draw(frames, (width, height)).
"""
import io
from math import ceil

from .errors import UsageError

BOX = 720, 1280
WIDE = 1440, 2560
MOST = 16
GAP = 2


def choose(spec, count, named=None):
    """Sorted frame numbers from frames, START:END[:STEP] ranges with an exclusive end, and names, split by commas.

    named maps the ID of a shot or action to its (start, end). Its first, middle and last frame stand for it.
    """
    chosen = set()
    for part in (part.strip() for part in spec.split(',')):
        if part in (named or {}):
            a, b = named[part]
            chosen |= {a, (a + b) // 2, b - 1}
            continue
        try:
            numbers = [int(x) for x in part.split(':')]
        except ValueError:
            ids = f' or an ID such as {", ".join(list(named)[:6])}' if named else ''
            raise UsageError(f'{part!r}: expected a frame, START:END[:STEP]{ids}') from None
        if len(numbers) == 1:
            chosen.add(numbers[0])
        elif len(numbers) < 4 and 0 <= numbers[0] < numbers[1] <= count and min(numbers[2:], default=1) > 0:
            chosen.update(range(*numbers))
        else:
            raise UsageError('expected START:END[:STEP] within the film, positive step')
    if not all(0 <= f < count for f in chosen):
        raise UsageError(f'frame outside 0..{count - 1}')
    return sorted(chosen)


def region(spec, width, height):
    """The box X,Y,W,H of a picture as four numbers."""
    try:
        x, y, w, h = (int(v) for v in spec.split(','))
    except ValueError:
        raise UsageError('expected --crop X,Y,W,H in whole pixels') from None
    if min(x, y) < 0 or min(w, h) < 1 or x + w > width or y + h > height:
        raise UsageError(f'the crop must lie inside the {width}x{height} picture')
    return x, y, w, h


def layout(count, width, height, wide=False, *, group=1):
    """Columns and cell size that show count pictures of one shape as large as the box allows, at most doubled."""
    across, down = WIDE if wide else BOX

    def scale(columns):
        return min(across / columns / width, down / ceil(count / columns) / height, 1 if (width, height) == BOX else 2)

    columns = max(range(group, count + 1, group), key=lambda n: (round(scale(n), 6), n))
    return columns, (max(1, int(width * scale(columns))), max(1, int(height * scale(columns))))


def sheet(draw, frames, labels, shape, wide=False, *, group=1):
    """(PNG, size) of these frames of one shape, each with its label in the corner."""
    from PIL import Image, ImageDraw, ImageFont

    columns, (width, height) = layout(len(frames), *shape, wide, group=group)
    step = width + GAP, height + GAP
    page = Image.new('RGB', (columns * step[0] - GAP, ceil(len(frames) / columns) * step[1] - GAP), '#171a20')
    pen, font = ImageDraw.Draw(page), ImageFont.load_default(size=13)
    for i, (picture, label) in enumerate(zip(draw(frames, (width, height)), labels, strict=True)):
        x, y = i % columns * step[0], i // columns * step[1]
        page.paste(picture, (x, y))
        left, top, right, bottom = pen.textbbox((x + 4, y + 2), label, font=font)
        pen.rectangle((left - 4, top - 2, right + 3, bottom + 2), fill='black')
        pen.text((x + 4, y + 2), label, fill='white', font=font)
    return plain(page)


def plain(picture):
    """(PNG, size) of one picture as it is."""
    data = io.BytesIO()
    picture.save(data, format='PNG', compress_level=3)
    return data.getvalue(), picture.size
