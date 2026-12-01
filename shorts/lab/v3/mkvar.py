#!/usr/bin/env python3
"""Three lighting/ground variants of the same stage, for a quick look test."""
import copy
import json
from pathlib import Path

OUT = Path("/workspace/shorts/lab/v3")
base = json.loads((OUT / "look.json").read_text())

STAGE = {
    "walls": [
        {"at": [-3.4, 0.5], "len": 7, "height": 1.3, "thick": 0.35, "rot": 0,
         "tex": "concrete_wall_008", "repeat": [2.5, 1.2]}
    ],
    "props": [
        {"kind": "mound", "at": [0, 4.0], "r": 1.2, "h": 0.16, "colour": "#a9a290"},
        {"kind": "plate", "at": [0, -1.2], "colour": "#e8e6e0"},
    ],
}

VARIANTS = {
    "a": {  # studio light, rock floor, tighter framing, no humans
        "env": {"hdri": "/assets/env/studio_small_08_1k.hdr", "strength": 1.15,
                "background": True, "backgroundIntensity": 0.85, "blur": 0.6},
        "exposure": 0.95,
        "light": {"hemi": 0.25, "key": 2.1, "fill": 0.35, "rim": 1.1},
        "post": {"bloom": True, "bloomStrength": 0.08, "grain": 0.035,
                 "vignette": 0.30, "contrast": 1.05, "saturation": 0.92,
                 "tint": "#ffffff", "tintMix": 0.05},
        "ground": {"tex": "rock_ground_02", "repeat": [26, 26], "colour": "#b9b6ae",
                   "normal": 0.45, "roughness": 1.0},
        "fog": {"colour": "#8f9196", "near": 24, "far": 90},
        "cam": {"type": "three_quarter", "target": [0.1, 0.55, 1.4], "az": -1.62,
                "rad": 4.2, "rad1": 3.8, "dy": 1.15, "fov": 34},
    },
    "b": {  # same, concrete floor
        "ground": {"tex": "concrete_wall_008", "repeat": [18, 18], "colour": "#c9c6bf",
                   "normal": 0.55, "roughness": 1.0},
    },
    "c": {  # outdoor, fine grass scale
        "env": {"hdri": "/assets/env/kloofendal_48d_partly_cloudy_1k.hdr", "strength": 0.85,
                "background": True, "backgroundIntensity": 0.55, "blur": 0.5},
        "exposure": 0.7,
        "ground": {"tex": "grass_medium_01", "repeat": [140, 140], "colour": "#8fa066",
                   "normal": 0.35, "roughness": 1.0},
        "fog": {"colour": "#aebfca", "near": 26, "far": 95},
    },
}

for name, over in VARIANTS.items():
    look = copy.deepcopy(base)
    look["id"] = "v3-" + name
    look["format"].update({"width": 540, "height": 960, "fps": 30, "dur": 2.0})
    stage = dict(STAGE)
    if "ground" in over:
        stage["ground"] = over["ground"]
    if "fog" in over:
        stage["fog"] = over["fog"]
    look["set"] = stage
    for k in ("env", "exposure", "light", "post"):
        if k in over:
            look[k] = over[k]
    look["actors"] = [a for a in look["actors"] if a["kind"] != "human"]
    look["beats"] = [look["beats"][0]]
    look["beats"][0]["t1"] = 2.0
    if "cam" in over:
        look["beats"][0]["cam"] = over["cam"]
    (OUT / (name + ".json")).write_text(json.dumps(look, indent=1))
    print("wrote", name)
