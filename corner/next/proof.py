from pathlib import Path
import sys, time
import play
from PIL import Image


def sheet(frames, w=270):
    play.data()
    play.setup(w, 4 if w >= 360 else 0)
    folder = play.HERE / "work/detail"
    start = time.monotonic()
    out = []
    for f in frames or [(s["start"] + s["end"]) // 2 for s in play.shots]:
        im = play.render(f)
        im.save(folder / f"fit{f}.jpg", quality=96)
        out.append(im)
    print("PASS", len(out), "frames", round(time.monotonic() - start, 2))
    h = out[0].height
    composite = Image.new("RGB", (w * 5, h * ((len(out) + 4) // 5)))
    for i, img in enumerate(out):
        composite.paste(img, (i % 5 * w, i // 5 * h))
    composite.save(folder / "board.jpg", quality=92)


if __name__ == "__main__":
    sheet(list(map(int, sys.argv[2:])), int(sys.argv[1]) if len(sys.argv) > 1 else 270)
