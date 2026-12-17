"""Keep decoded shot edges, selects, dense motion strips and end portraits."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw
import subprocess as sp, json, sys, hashlib
from storage import output
from sound import dump

folder = output("out/part13")
path = output(sys.argv[1])
draft = "early" in path.parts or path.name == "review.mp4"
dest = path.parent / "detail" if "early" in path.parts else folder / ("review/detail" if draft else "detail")
dest.mkdir(parents=True, exist_ok=True)
b = json.load(open("part13/shots.json"))
frames = b["frames"]
shots = b["shots"]
ids = {s["id"]: s for s in shots}
native = {f for s in shots for f in [s["start"], s["end"] - 1, (s["start"] + s["end"]) // 2]}
native.update([1,2,7,9,13,15,20,23,29,30,31,34,35,38,41,59,60,61,frames-7])
native.update(range(frames))
w = 360 if draft else 720
h = w * 16 // 9
with ThreadPoolExecutor(max_workers=4) as images, sp.Popen(
    ["ffmpeg", "-v", "error", "-xerror", "-i", path, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
    stdout=sp.PIPE,
) as proc:
    for s in shots:
        cols = min(10, s["duration"])
        sheet = Image.new("RGB", (cols * 108, ((s["duration"] + cols - 1) // cols) * 192))
        jobs=[]
        for j, f in enumerate(range(s["start"], s["end"])):
            im = Image.frombytes("RGB", (w, h), proc.stdout.read(w * h * 3))
            if f in native:
                jobs.append(images.submit(im.save,dest / f"{f:04}.png", compress_level=1))
            sheet.paste(im.resize((108, 192), Image.Resampling.BILINEAR), (j % cols * 108, j // cols * 192))
        for job in jobs:job.result()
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
