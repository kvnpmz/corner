"""Render a 150-frame excerpt through the released episode's shot and encoder."""

from pathlib import Path
import sys, json, hashlib
from PIL import Image

for name, expected in json.load(open("engine/manifest.json")).items():
    assert hashlib.sha256((Path("engine") / name).read_bytes()).hexdigest() == expected
import play
from encode import encode
from business import START

width = int(sys.argv[1]) if len(sys.argv) > 1 else 720
play.setup(width, 4)
play.data()


def frame(i):
    assert 0 <= i < 150
    return play.render(i + START)


if len(sys.argv) > 2:
    for i in map(int, sys.argv[2:]):
        frame(i).save(f"proof/{i:03}.png")
else:
    encode(frame, "Vespro.mp4", width, 0, 150, "assets/vespro.wav")
