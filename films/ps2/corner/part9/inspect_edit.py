"""Keep decoded shot edges, selects, dense motion strips and end portraits."""

from pathlib import Path
from PIL import Image, ImageDraw
import subprocess as sp, json, sys, hashlib
from storage import output
from sound import dump

folder = output("out/part9")
path = output(sys.argv[1])
draft = "early" in path.parts or path.name == "review.mp4"
dest = path.parent / "detail" if "early" in path.parts else folder / ("review/detail" if draft else "detail")
dest.mkdir(parents=True, exist_ok=True)
b = json.load(open("part9/shots.json"))
frames = b["frames"]
shots = b["shots"]
ids = {s["id"]: s for s in shots}
native = {f for s in shots for f in [s["start"], s["end"] - 1, (s["start"] + s["end"]) // 2]}
native.update([frames - 8, frames - 5, frames - 3, ids["held"]["end"] - 6])
native.update([ids["give"]["start"] + q for q in (12, 20, 26, 35)])
for s in shots:
    if s["id"] in ("axis", "find", "held", "meet", "lift"):
        native.update(range(s["start"], s["end"]))
w = 360 if draft else 720
h = w * 16 // 9
with sp.Popen(
    ["ffmpeg", "-v", "error", "-xerror", "-i", path, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
    stdout=sp.PIPE,
) as proc:
    for s in shots:
        cols = min(10, s["duration"])
        sheet = Image.new("RGB", (cols * 108, ((s["duration"] + cols - 1) // cols) * 192))
        for j, f in enumerate(range(s["start"], s["end"])):
            im = Image.frombytes("RGB", (w, h), proc.stdout.read(w * h * 3))
            if f in native:
                im.save(dest / f"{f:04}.png", compress_level=1)
            sheet.paste(im.resize((108, 192), Image.Resampling.BILINEAR), (j % cols * 108, j // cols * 192))
        sheet.save(dest / f"run-{s['id']}.jpg", quality=95, subsampling=0)
    assert proc.stdout.read() == b"" and proc.wait() == 0
dump(
    dest / "frames.json",
    dict(
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        frames=frames,
        native=sorted(native),
        strips=shots,
    ),
)
print("Decoded", frames, "frames;", len(native), "native saved", dest)
