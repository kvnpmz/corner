#!/usr/bin/env python3
"""tank3d: render one still per shot, at a given fraction of each shot, into stills/."""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
tl = json.loads((HERE / "timeline.json").read_text())
frac = float(sys.argv[1]) if len(sys.argv) > 1 else 0.55
only = sys.argv[2] if len(sys.argv) > 2 else None
fps = tl["fps"]
out = HERE / "stills"
out.mkdir(exist_ok=True)
for sh in tl["shots"]:
    if only and sh["id"] != only:
        continue
    t = float(sh["start"]) + float(sh["dur"]) * frac
    n = int(round(t * fps))
    subprocess.run(["node", str(HERE / "shoot.mjs"), "http://127.0.0.1:8123/tank3d/index.html",
                    str(out), "1", str(fps), str(n), "1080", "1920"],
                   check=True, env={**__import__("os").environ, "IMG": "jpg"},
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    src = out / ("f_%05d.jpg" % n)
    src.replace(out / ("%s.jpg" % sh["id"]))
print("ok")
