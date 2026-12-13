"""Detailed probe of the encoded master, including the fast passage through service."""

from pathlib import Path
from PIL import Image, ImageDraw
import subprocess as sp, json, sys

dst = Path("out/part8/detail")
dst.mkdir(parents=True, exist_ok=True)
p = Path(sys.argv[1])
runs = [
    (0, 30),
    (162, 211),
    (508, 549),
    (549, 641),
    (701, 755),
    (1011, 1071),
    (1071, 1110),
    (1110, 1147),
    (1147, 1188),
    (1188, 1232),
    (1232, 1268),
    (1268, 1302),
    (1302, 1324),
    (1401, 1450),
    (1512, 1557),
    (1655, 1729),
]
pics = {f for a, z in runs for f in range(a, z)}
native = [
    2,
    0,
    5,
    13,
    212,
    327,
    431,
    730,
    871,
    1092,
    1125,
    1153,
    1168,
    1198,
    1220,
    1246,
    1279,
    1319,
    1431,
    1530,
    1672,
    1691,
    1728,
]
thumb = {}
with sp.Popen(
    ["ffmpeg", "-v", "error", "-xerror", "-i", p, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
    stdout=sp.PIPE,
) as pr:
    for f in range(json.load(open("part8/shots.json"))["frames"]):
        b = pr.stdout.read(720 * 1280 * 3)
        if f not in pics and f not in native:
            continue
        im = Image.frombytes("RGB", (720, 1280), b)
        if f in native:
            im.save(dst / f"{f:04}.png")
        thumb[f] = im.resize((162, 288))
    assert not pr.stdout.read() and pr.wait() == 0
for a, z in runs:
    im = Image.new("RGB", (162 * 9, 288 * ((z - a + 8) // 9)))
    for f in range(a, z):
        t = thumb[f]
        ImageDraw.Draw(t).text((4, 5), str(f), stroke_width=2, stroke_fill="black")
        im.paste(t, (162 * ((f - a) % 9), 288 * ((f - a) // 9)))
    im.save(dst / f"run{a}.jpg", quality=96)
