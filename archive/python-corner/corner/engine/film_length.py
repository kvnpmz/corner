"""Frame clock and inclusive bounds for a complete Corner film."""

FPS = 30
MIN_FRAMES = 50 * FPS
MAX_FRAMES = 60 * FPS


class EditBoundsError(ValueError):
    """A timing change crossed a fixed cut or the limits of the scene."""


class FilmLengthError(EditBoundsError):
    """The resolved end lies outside the full film's running time."""


def check_length(frames):
    if type(frames) is not int or not MIN_FRAMES <= frames <= MAX_FRAMES:
        raise FilmLengthError(
            f"end: got {frames} frames, the film must be {MIN_FRAMES}..{MAX_FRAMES} frames "
            f"(50–60 seconds at {FPS} fps)"
        )
