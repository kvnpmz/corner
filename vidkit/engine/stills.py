#!/usr/bin/env python3
"""vidkit: render one still per shot into stills/ so you can look before rendering 900 frames.
usage: stills.py <project_dir> [fraction_of_shot] [shot_id]
"""
import json, os, subprocess, sys
from pathlib import Path

HERE = Path(sys.argv[1]).resolve()
frac = float(sys.argv[2]) if len(sys.argv) > 2 else 0.55
only = sys.argv[3] if len(sys.argv) > 3 else None
tl = json.loads((HERE / "timeline.json").read_text())
fps, W, H = tl["fps"], tl["width"], tl["height"]
out = HERE / "stills"
out.mkdir(exist_ok=True)
url = "http://127.0.0.1:8123/" + str(HERE.relative_to("/workspace")) + "/index.html"
for sh in tl["shots"]:
    if only and sh["id"] != only:
        continue
    t = float(sh["start"]) + float(sh["dur"]) * frac
    n = int(round(t * fps))
    subprocess.run(["node", "/workspace/vidkit/engine/shoot.mjs", url, str(out), "1",
                    str(fps), str(n), str(W), str(H)], check=True, env={**os.environ, "IMG": "jpg"},
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    (out / ("f_%05d.jpg" % n)).replace(out / ("%s.jpg" % sh["id"]))
print("stills ok:", ", ".join(sorted(p.stem for p in out.glob("*.jpg"))))
