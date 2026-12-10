"""layout.py - sit the posed hero on the lounge chair and place the mug in his hand.

Chair (world, yaw 0, facing +z): seat top at SEAT_Y, backrest hinged at z=0 leaning back
BACK_DEG from vertical. The hero is tilted back the same angle, then slid down onto the seat
and back against the rest. Writes media/layout.json for edit.tsx.

usage: python3 kit/layout.py [pose]
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MEDIA = os.path.join(HERE, "..", "media")
POSE = sys.argv[1] if len(sys.argv) > 1 else "lounge"
SEAT_Y, BACK_DEG, GAP = 0.36, 38.0, 0.004

d = json.load(open(os.path.join(MEDIA, f"hero_{POSE}.json")))
verts = np.array(d["verts"])
pts = {k: np.array(q) for k, q in d["points"].items()}

t = math.radians(-BACK_DEG)
rx = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])
tv = verts @ rx.T

n = np.array([0, math.sin(math.radians(BACK_DEG)), math.cos(math.radians(BACK_DEG))])
seat_band = tv[:, 1] < tv[:, 1].min() + 0.05
back_band = tv[:, 1] > tv[:, 1].min() + 0.25
dy = SEAT_Y + GAP - tv[:, 1].min()
lo = tv + [0, dy, 0]
dz = (GAP - (lo[back_band] @ n - SEAT_Y * n[1]).min()) / n[2]
pos = np.array([0.0, dy, dz])
world = lambda q: (rx @ q) + pos

palm, wrist = world(pts["palm_R"]), world(pts["wrist_R"])
tip = world(pts["tip_R"])

grip = (palm + tip) / 2 + np.array([0, -0.01, 0])
out_dir = grip - world(pts["chest"]); out_dir[1] = 0; out_dir /= np.linalg.norm(out_dir)
mug = grip + out_dir * 0.05
mug_yaw = math.atan2(-out_dir[2], out_dir[0])
out = {
    "seatY": SEAT_Y, "backDeg": BACK_DEG,
    "hero": {"position": pos.round(4).tolist(), "tilt": round(t, 5)},
    "mug": mug.round(4).tolist(), "mugYaw": round(mug_yaw, 4),
    "head": world(pts["head"]).round(4).tolist(),
    "eyes": world(pts["eyes"]).round(4).tolist(),
    "chest": (world(pts["chest"]) + rx @ pts["chest_n"] * 0.1).round(4).tolist(),
    "chestTilt": round(-math.atan2(*(rx @ pts["chest_n"])[[1, 2]]), 5),
}
json.dump(out, open(os.path.join(MEDIA, "layout.json"), "w"), indent=1)
print(json.dumps(out))
