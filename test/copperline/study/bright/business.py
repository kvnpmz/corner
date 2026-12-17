"""Supply the episode's play module with a cast, set, blocking and cut list."""

from stage import *
from motion import ease, keys, mix, pulse
from pathlib import Path
from craft import world, Artwork
import painter, porto, feline

# Hold the 150 frames of this take in the evening slot of Part 12.
START = 116
N = START + 150
cut = [dict(id="wave", start=START, duration=150, visible="Y")] * N


def build():
    return Batch()


def coupe():
    return Batch()


def loggia():
    for path in sorted(Path("assets").glob("*.png")):
        register(path.stem, Image.open(path))
    b = Batch()
    porto.backdrop(Artwork(b))
    return b


def loadcast():
    return dict(Y=painter.Renzo())


def bind(cast):
    pass


def motion(w, f):
    # This anchor belongs to the lens, separate from the actor's moving eyes.
    r = painter.block(f - START)
    r[:3] = (
        world([0, 0.221, 0])
        + [0, 0.089, 0]
        - 0.047 * rot(0, -51)[:, 2]
        + [0.043 * cos(radians(-51)), 0, -0.043 * sin(radians(-51))]
    )
    return r


def figure(b, w, f, rows, actor):
    f -= START
    m = Artwork(b)
    pose = feline.position(f)
    actor.draw(m, f, rows[w], pose)
    feline.draw(m, f, pose)


def footprints(*a):
    return []


def props(b, f, rows, active):
    porto.balcony(Artwork(b), f - START)
