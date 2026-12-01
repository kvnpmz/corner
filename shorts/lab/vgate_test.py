#!/usr/bin/env python3
"""Prove the v2 picture gate bites: blank frames, frozen frames, no annotations."""
import json
import sys
from pathlib import Path

sys.path.insert(0, "/workspace/shorts/scripts")
import check as qc

PROJ = Path("/workspace/shorts/lab/vgate")
(PROJ / "frames").mkdir(parents=True, exist_ok=True)

from PIL import Image, ImageDraw

# 60 frames @30fps = 2 s: first half flat black, second half a static blue box
for i in range(60):
    im = Image.new("RGB", (270, 480), (0, 0, 0))
    if i >= 30:
        d = ImageDraw.Draw(im)
        d.rectangle([60, 120, 200, 340], fill=(40, 80, 160))
    im.save(PROJ / "frames" / ("f_%05d.png" % i))

look = {"v2": True, "format": {"width": 270, "height": 480, "fps": 30},
        "beats": [{"t0": 0.0, "t1": 1.0, "annot": []},
                  {"t0": 1.0, "t1": 2.0, "annot": [{"kind": "label", "text": "X"}]}]}
story = {"scenes": [{"id": "c01", "start": 0.0, "dur": 1.0},
                    {"id": "c02", "start": 1.0, "dur": 1.0}]}
problems = qc.visual(PROJ, story, look)
print("problems:", problems)
assert problems, "gate did not fire on a blank/frozen picture"
assert any("blank" in p for p in problems), problems
print("STEP ok vgate %d problems" % len(problems))
