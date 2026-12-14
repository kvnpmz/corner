"""Matching portraits. The first row uses the first-pass paint settings for each man."""

from company import *
from pathlib import Path
import stage

out = Path("out/part9/comparisons")


def pose(w, actor, screen, yaw=0, jaw=0, smile=0, close=False):
    b = Batch()
    h = A([0, heights[w], 0])
    R = rot(0, yaw, 2)
    actor.head(b, h + [0, 0.027, 0], R, jaw, smile, 0, 0.2, (-1.3, -7))
    coiffure(b, w, h + [0, 0.027, 0], R)
    upper(b, w, h, rot(0, yaw * 0.5), 0)
    shadow.cast(b, h)
    screen.start()
    at = h + [0, 0.006 if close else -0.032, 0]
    camera(at + [0, 0.022, 0.651], at, 27 if close else 37, screen.sz[0] / screen.sz[1])
    b.draw()
    pic = screen.read()
    b.release()
    return pic


def main():
    stage.direction = (0.94, 0.56, 0.82)
    stage.ambient = (0.49, 0.482, 0.49)
    stage.keycolor = (0.538, 0.479, 0.39)
    sc = Screen(342, 436, 4)
    for w in "MG":
        tile = Image.new("RGB", (342 * 4, 872))
        for i in range(2):
            a = Actor(w, bool(i), bool(i))
            skin[w] = a.skin
            for j, args in enumerate([(0, 0, 0), (12, 0, 0.82), (-9, 0.83, 0.17), (-34, 0.09, 0.34)]):
                tile.paste(pose(w, a, sc, *args, True), (j * 342, i * 436))
        tile.save(out / (w + "-repair.png"))
    actors = loadcast()
    grid = Image.new("RGB", (342 * 5, 436 * 4))
    for i, w in enumerate("MGDXBSPCJV L KNAFEIOR".replace(" ", "")):
        grid.paste(pose(w, actors[w], sc, -12 if i % 2 else 12, 0.04, 0.42), (342 * (i % 5), 436 * (i // 5)))
    grid.save(out / "cast.jpg", quality=96)


if __name__ == "__main__":
    main()
