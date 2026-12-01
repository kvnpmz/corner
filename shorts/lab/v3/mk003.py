#!/usr/bin/env python3
"""v3 studio look for 003: textured concrete stage, env light, ball only.

No people: at this scale a capsule human reads as a toy and drags the frame down.
The stage, the marks and the ball carry the story instead.
"""
import hashlib
import json
from pathlib import Path

PROJ = Path("/workspace/shorts/projects/2026-11-30/003-curveball-spin-drop")
OUT = Path("/workspace/shorts/lab/v3")
words = json.loads((PROJ / "vo" / "words.json").read_text())
cl = words["clauses"]

REAL = [[0.10, 1.30, 7.4], [0.20, 0.95, 4.4], [0.62, 0.62, 0.6], [0.34, 0.32, -1.95]]
STRAIGHT = [[0.10, 1.30, 7.4], [0.05, 0.78, 0.8], [0.05, 0.50, -1.95]]

CAMS = [
    {"type": "three_quarter", "target": [0.0, 0.9, 5.6], "az": -1.9, "az1": -1.78,
     "rad": 8.5, "rad1": 7.8, "dy": 2.6, "dy1": 2.3, "fov": 34},
    {"type": "cut_in", "target": "ball", "az": -1.25, "az1": -1.08,
     "rad": 1.15, "rad1": 1.0, "fov": 42},
    {"type": "three_quarter", "target": [0.10, 1.15, 7.0], "az": -1.15, "az1": -1.0,
     "rad": 4.2, "rad1": 3.7, "dy": 1.3, "dy1": 1.15, "fov": 34},
    {"type": "arc", "target": "ball", "az": 0.55, "az1": 1.45,
     "rad": 1.9, "rad1": 1.6, "fov": 40},
    {"type": "three_quarter", "target": [0.35, 0.72, 3.4], "az": 0.05, "az1": 0.15,
     "rad": 2.9, "rad1": 2.5, "dy": 0.7, "dy1": 0.62, "fov": 38},
    {"type": "tactical", "target": [0.25, 0.5, 1.2], "az": 0.55, "az1": 0.45,
     "rad": 5.8, "rad1": 5.3, "dy": 4.6, "dy1": 4.2, "fov": 40},
    {"type": "three_quarter", "target": [0.35, 0.6, -1.9], "az": -1.62, "az1": -1.50,
     "rad": 4.8, "rad1": 4.2, "dy": 1.5, "dy1": 1.35, "fov": 36},
    {"type": "cut_in", "target": [0.30, 0.42, -1.9], "az": -1.30, "az1": -1.15,
     "rad": 1.5, "rad1": 1.3, "dy": 0.45, "dy1": 0.4, "fov": 44},
]

ANNOT = [
    [{"kind": "label", "at": "ball", "text": "Curveball", "sub": "looks like magic",
      "dx": 58, "dy": -90, "colour": "#F2F6FF", "size": 0.019}],
    [{"kind": "label", "at": "ball", "text": "Backspin", "dx": 66, "dy": -84,
      "colour": "#FFC24B", "size": 0.020}],
    [{"kind": "arrow", "from": [0.10, 1.55, 7.9], "to": [0.10, 1.2, 6.2],
      "colour": "#FFC24B", "label": "SNAP", "px": 4, "dx": 26, "dy": -6}],
    [{"kind": "label", "at": "ball", "text": "2,000 RPM", "dx": 60, "dy": -76,
      "colour": "#FFC24B", "size": 0.021},
     {"kind": "path", "points": REAL, "colour": "#4CD7F0", "alpha": 0.35,
      "dash": [8, 12], "px": 2, "prog": [0, 0.08]}],
    [{"kind": "arrow", "from": [1.35, 1.0, 3.6], "to": [0.55, 0.78, 3.5],
      "colour": "#4CD7F0", "label": "AIR", "px": 3, "dx": 8, "dy": -22}],
    [{"kind": "path", "points": STRAIGHT, "colour": "#8B99B4", "alpha": 0.45,
      "dash": [10, 14], "px": 2},
     {"kind": "path", "points": REAL, "colour": "#4CD7F0", "px": 3, "prog": [0.28, 0.70]},
     {"kind": "arrow", "from": [1.7, 0.55, 1.1], "to": [1.7, 1.5, 1.1],
      "colour": "#FFC24B", "label": "LIFT", "px": 3, "dx": 12, "dy": 2},
     {"kind": "label", "at": [0.62, 0.55, 1.5], "text": "More air", "dx": 52, "dy": -34,
      "colour": "#FF4B4B", "size": 0.016},
     {"kind": "label", "at": [0.05, 0.5, 1.3], "text": "Less air", "dx": -14, "dy": -46,
      "colour": "#57D98A", "size": 0.016, "align": "right"}],
    [{"kind": "ring", "at": [0.05, 0.02, -1.95], "r0": 0.16, "r1": 0.9,
      "colour": "#FFC24B", "px": 3}],
    [{"kind": "ring", "at": [0.34, 0.02, -1.95], "r0": 0.14, "r1": 0.8,
      "colour": "#FFC24B", "px": 3},
     {"kind": "arrow", "from": [0.95, 0.55, -1.85], "to": [0.42, 0.33, -1.95],
      "colour": "#FF4B4B", "label": "DROP", "px": 3, "dx": 4, "dy": -14},
     {"kind": "label", "at": "ball", "text": "Late", "dx": 62, "dy": -78,
      "colour": "#FFC24B", "size": 0.021}],
]

beats = []
for i, c in enumerate(cl):
    beats.append(dict(t0=c["start"], t1=c["end"], text=c["text"], words=c["words"],
                      device="none", cam=CAMS[i], annot=ANNOT[i]))

look = {
    "v2": True,
    "id": "003-curveball-spin-drop",
    "format": {"width": 1080, "height": 1920, "fps": 30, "dur": round(words["total"], 3)},
    "draft": False,
    "quality": {"shadows": True, "antialias": True},
    "res": "fhd",
    "runtime": {"name": "fast", "min": 28, "max": 32, "words": 80},
    "exposure": 0.86,
    "grade": "contrast(1.07) saturate(0.88) brightness(1.03)",
    "env": {"hdri": "/assets/env/studio_small_08_1k.hdr", "strength": 1.0,
            "background": False},
    "bgTop": "#4e5a66", "bgMid": "#3b444e", "bgBot": "#242b34",
    "light": {"hemi": 0.5, "key": 2.6, "fill": 0.6, "rim": 1.4},
    "caption": {"size": 0.033, "y": 0.85,
                "emphasis": ["MAGIC", "BACKSPIN", "SNAP", "2000", "DROP", "LATE"]},
    "set": {
        "scale": 1.0,
        "ground": {"tex": "concrete_wall_008", "size": [60, 60], "repeat": [40, 40],
                   "colour": "#c4cad1", "normal": 0.28, "roughness": 1.0},
        "fog": {"colour": "#3b444e", "near": 14, "far": 58},
        "walls": [],
        "props": [
            {"kind": "mound", "at": [0, 8.0], "r": 1.5, "h": 0.16, "colour": "#bdb4a2"},
            {"kind": "plate", "at": [0, -2.0], "colour": "#eceae4"},
            {"kind": "marker", "at": [0, 8.0], "r": 0.12, "colour": "#8d99a6"},
        ],
    },
    "actors": [
        {"id": "ball", "kind": "sphere", "radius": 0.075, "seams": True,
         "colour": "#f7f5f0", "seamColour": "#b8303f", "roughness": 0.35,
         "path": REAL, "t0": 6.4, "t1": 31.2, "ease": "smooth", "loop": False,
         "spin": [4.0, 9.0, 0.0]},
    ],
    "beats": beats,
}
body = {k: v for k, v in look.items() if k != "lookHash"}
look["lookHash"] = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]
(OUT / "look003.json").write_text(json.dumps(look, indent=1))
small = json.loads(json.dumps(look))
small["format"].update({"width": 540, "height": 960})
(OUT / "look003_small.json").write_text(json.dumps(small, indent=1))
print("beats=%d dur=%.3f" % (len(beats), look["format"]["dur"]))
