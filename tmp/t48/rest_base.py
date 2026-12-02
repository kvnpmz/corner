#!/usr/bin/env python3
"""Render the accepted GLB at the origin twice (with/without the actor) so the
rest-pose silhouette can be masked exactly.  /workspace/venv/bin/python tmp/t48/rest_base.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import json
import pilot_shot005 as P

spec = json.loads((P.PROJ / "scene" / "spec.json").read_text())
scene = dict(spec["scenes"][4])
scene["camera"] = {"at": [0.0, 0.0, 0.9], "az": 0.0, "rad": 3.2, "dy": 0.95,
                   "fov": 40.0}
blue = [a for a in spec["actors"] if a.get("id") == "blue"]
shots = [
    {"out": str(P.OUT / "rest_glb.png"), "time": 0.0, "w": 720, "h": 1280,
     "scene": dict(scene, actor_states={"blue": {"at": [0, 0, 0], "pose": "stand",
                                                  "yaw": 0.0, "scale": 1.0,
                                                  "t0": 0}})},
    {"out": str(P.OUT / "rest_empty.png"), "time": 0.0, "w": 720, "h": 1280,
     "scene": dict(scene, actor_states={"blue": {"t0": 999}})},
]
P.render_pilot(dict(spec, actors=blue), shots, P.GLB)
print("ok")
