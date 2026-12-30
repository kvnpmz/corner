"""Tell a picture that holds still from a movie that stopped drawing.

Holding still is a choice. A blink, a breath or one turning head shows that the picture is alive,
however little of the frame it fills, so change is measured in the busiest small square and never
averaged over the frame. Only a mismatch with the directed scene is a failure.
"""
import numpy as np
from PIL import Image

SIZE = 180, 320
SQUARE = 10
VISIBLE = 2.0
SHORTEST = 10
NOTICEABLE = 30
JUMP = 25


def motion(previous, current, hidden):
    """Mean absolute luma change outside the captions of both pictures."""
    return np.abs(current - previous)[~hidden].mean()


def luma(image):
    """Rec.709 brightness on the measuring grid, from a movie frame or a live render of any width."""
    if image.size != SIZE:
        image = image.convert("RGB").resize(SIZE, Image.Resampling.BOX)
    return np.asarray(image.convert("L", (0.2126, 0.7152, 0.0722, 0)), dtype=np.int16)


def exposure(scene):
    """Spread and fractions crushed to black and white, on the scene outside subtitle boxes."""
    return scene.std(), (scene < 8).mean(), (scene > 245).mean()


def suspect(spread, black, white):
    """The movie exposure rule, for one sample or arrays of decoded measurements."""
    return (spread <= 12) | (np.maximum(black, white) > 0.6)


def squares(values):
    """Mean of every small square, 40 pixels wide in the delivered picture."""
    h, w = values.shape
    return values.astype(float).reshape(h // SQUARE, SQUARE, w // SQUARE, SQUARE).mean((1, 3))


def change(a, b, text=False):
    """Brightness change in every square, of 255. Encoding one frozen picture again moves 0.6 at most.

    text marks the pixels that show subtitles in either picture. They say nothing about the scene.
    """
    return squares(np.where(text, 0, np.abs(a - b)))


class Runs:
    """Collect the stretches in which no square of the picture visibly changes."""

    def __init__(self, cuts):
        self.cuts, self.found, self.start = set(cuts), [], None

    def add(self, f, y, text=False):
        if self.start is None or f in self.cuts or change(self.first, y, self.text | text).max() >= VISIBLE:
            self.close(f)
            self.start, self.first, self.text = f, y, text

    def close(self, end):
        if self.start is not None and end - self.start >= SHORTEST:
            self.found.append([self.start, end])


def _view(row, points):
    eye, aim, fov = np.array(row[:3], float), np.array(row[3:6], float), row[6]
    ahead = (aim - eye) / np.linalg.norm(aim - eye)
    side = np.cross(ahead, [0, 1, 0])
    side /= np.linalg.norm(side)
    offset = points - eye
    depth = np.maximum(offset @ ahead, 1e-6)
    scale = SIZE[1] / 2 / np.tan(np.radians(fov) / 2)
    return np.stack([offset @ side, -offset @ np.cross(side, ahead)], -1) / depth[..., None] * scale


def camera_change(y, before, after, text=False):
    """How much picture y should change when its camera moves between two rows of the shot list.

    Points at the aim distance are followed from one view to the other. The brightness they cross on
    the way comes from the picture itself, so a move over a blank wall expects nothing.
    """
    eye, aim = np.array(before[:3], float), np.array(before[3:6], float)
    ahead = aim - eye
    distance = np.linalg.norm(ahead)
    ahead /= distance
    side = np.cross(ahead, [0, 1, 0])
    side /= np.linalg.norm(side)
    up = np.cross(side, ahead)
    h, w = y.shape
    reach = distance * np.tan(np.radians(before[6]) / 2) / (h / 2)
    rows, columns = np.mgrid[SQUARE / 2:h:SQUARE, SQUARE / 2:w:SQUARE]
    points = aim + reach * ((columns - w / 2)[..., None] * side - (rows - h / 2)[..., None] * up)
    shift = np.repeat(np.repeat(_view(after, points) - _view(before, points), SQUARE, 0), SQUARE, 1)
    down, across = np.gradient(y.astype(float))
    return float(squares(np.where(text, 0, np.abs(across * shift[..., 0] + down * shift[..., 1]))).max())


def moments(first, end):
    """Frames that sample a still run, its first and last among them."""
    return sorted({int(f) for f in np.linspace(first, end - 1, min(8, 2 + (end - first) // NOTICEABLE))})


def lost(scene, movie, text=False):
    """Largest change that two fresh renders show and the same two movie frames do not, or None."""
    wanted, shown = change(*scene, text), change(*movie, text)
    missing = np.where((wanted >= 2 * VISIBLE) & (shown < wanted / 3), wanted, 0)
    return float(missing.max()) if missing.any() else None
