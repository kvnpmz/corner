#!/usr/bin/env python3
"""Build a v2 look.json for the curveball proof from real vo timings.

Stage plan (x lateral, z depth):
  mound  z = +8.2   plate z = -2.0   catcher z = -3.7
  ball   starts in the pitcher's hand, leaves at the release beat,
         bends (x up to +0.58) then drops to the plate.
"""
import json
from pathlib import Path

PROJ = Path("/workspace/shorts/projects/2026-11-30/003-curveball-spin-drop")
OUT = Path("/workspace/shorts/lab/curveball")
OUT.mkdir(parents=True, exist_ok=True)
words = json.loads((PROJ / "vo" / "words.json").read_text())
cl = words["clauses"]

STRAIGHT = [[0.10, 1.30, 7.4], [0.05, 0.78, 0.8], [0.05, 0.50, -1.95]]
REAL = [[0.10, 1.30, 7.4], [0.20, 0.95, 4.4], [0.62, 0.62, 0.6], [0.34, 0.32, -1.95]]

beat_spec = [
    # 1 - ball in the hand, "looks like magic"
    dict(cam=dict(type="three_quarter", target=[0.0, 1.05, 8.0], az=-1.95, az1=-1.80,
                  rad=5.2, rad1=4.7, fov=38, dy=2.5, dy1=2.2),
         annot=[
             dict(kind="label", at="ball", text="Curveball", sub="looks like magic",
                  dx=-34, dy=-122, colour="#F2F6FF", size=0.020),
         ]),
    # 2 - cut in on the spinning ball
    dict(cam=dict(type="cut_in", target="ball", az=-1.25, az1=-1.05,
                  rad=2.1, rad1=1.85, fov=46),
         annot=[
             dict(kind="label", at="ball", text="Backspin", dx=56, dy=-58,
                  colour="#FFC24B", size=0.021),
             dict(kind="arrow", **{"from": [0.34, 1.52, 7.34]}, to=[0.28, 0.96, 7.34],
                  colour="#4CD7F0", px=4),
             dict(kind="arrow", **{"from": [-0.34, 0.96, 7.34]}, to=[-0.28, 1.52, 7.34],
                  colour="#4CD7F0", px=4),
         ]),
    # 3 - release: wrist snaps
    dict(cam=dict(type="three_quarter", target=[0.10, 1.25, 7.15], az=-1.15, az1=-1.00,
                  rad=3.8, rad1=3.4, fov=38, dy=1.5, dy1=1.35),
         annot=[
             dict(kind="arrow", **{"from": [0.12, 1.45, 7.1]}, to=[0.18, 1.20, 5.7],
                  colour="#FFC24B", label="SNAP", px=6, dx=26, dy=-4),
         ]),
    # 4 - ball in flight, spin count
    dict(cam=dict(type="arc", target="ball", az=0.55, az1=1.45,
                  rad=2.9, rad1=2.5, fov=44),
         annot=[
             dict(kind="label", at="ball", text="2,000 RPM", dx=52, dy=-44,
                  colour="#FFC24B", size=0.022),
             dict(kind="path", points=REAL, colour="#4CD7F0", alpha=0.45,
                  dash=[8, 12], px=3, prog=[0, 0.08]),
         ]),
    # 5 - airflow on the seams, side view
    dict(cam=dict(type="three_quarter", target=[0.35, 0.75, 3.4], az=0.05, az1=0.15,
                  rad=4.8, rad1=4.2, fov=40, dy=1.6, dy1=1.45),
         annot=[
             dict(kind="arrow", **{"from": [1.55, 0.95, 3.6]}, to=[0.62, 0.78, 3.5],
                  colour="#4CD7F0", label="AIR", px=5, dx=6, dy=-18),
             dict(kind="label", at="ball", text="Seams catch air", dx=-36, dy=-104,
                  colour="#F2F6FF", size=0.017),
         ]),
    # 6 - top-down: both paths, pressure sides, lift
    dict(cam=dict(type="tactical", target=[0.25, 0.55, 1.2], az=0.55, az1=0.45,
                  rad=7.2, rad1=6.8, fov=42, dy=5.4, dy1=5.0),
         annot=[
             dict(kind="path", points=STRAIGHT, colour="#8B99B4", alpha=0.6,
                  dash=[10, 14], px=3),
             dict(kind="path", points=REAL, colour="#4CD7F0", px=5, prog=[0.28, 0.70]),
             dict(kind="arrow", **{"from": [2.1, 0.55, 1.0]}, to=[2.1, 1.75, 1.0],
                  colour="#FFC24B", label="LIFT", px=5, dx=14, dy=4),
             dict(kind="label", at=[0.62, 0.55, 1.6], text="More air", dx=40, dy=-40,
                  colour="#FF4B4B", size=0.017),
             dict(kind="label", at=[0.05, 0.5, 1.4], text="Less air", dx=-6, dy=-52,
                  colour="#57D98A", size=0.017, align="right"),
         ]),
    # 7 - the batter swings where the ball was
    dict(cam=dict(type="three_quarter", target=[0.40, 0.85, -2.1], az=-1.62, az1=-1.50,
                  rad=6.0, rad1=5.5, fov=36, dy=2.3, dy1=2.1),
         annot=[
             dict(kind="ring", at=[0.05, 0.02, -1.95], r0=0.18, r1=1.0,
                  colour="#FFC24B", px=4),
             dict(kind="label", at=[0.05, 0.06, -1.95], text="Where he swings",
                  dx=-96, dy=-70, colour="#F2F6FF", size=0.017, align="right"),
         ]),
    # 8 - ball crosses the plate low and late
    dict(cam=dict(type="cut_in", target=[0.30, 0.42, -1.9], az=-1.30, az1=-1.15,
                  rad=2.5, rad1=2.2, fov=46, dy=0.62, dy1=0.55),
         annot=[
             dict(kind="ring", at=[0.34, 0.02, -1.95], r0=0.16, r1=0.9,
                  colour="#FFC24B", px=4),
             dict(kind="arrow", **{"from": [0.95, 0.55, -1.85]}, to=[0.42, 0.33, -1.95],
                  colour="#FF4B4B", label="DROP", px=5, dx=4, dy=-16),
             dict(kind="label", at="ball", text="Late", dx=58, dy=-64,
                  colour="#FFC24B", size=0.022),
         ]),
]

PROMPTS = [
    "diorama mound, pitcher holding a white baseball, top light, slow push in",
    "macro of the baseball with red seams, backspin arrows, dark mat",
    "pitcher releases, wrist snap arrow, ball leaves the hand",
    "ball in flight, arc camera, spin counter, dashed trail",
    "side view, air arrows into the spinning seams",
    "top down, straight ghost path against the bent real path, lift arrow",
    "plate area, batter swings at empty space, ring on the plate",
    "low ball crosses the plate late, drop arrow, plate ring",
]

# gate-compatible fields: check.py reads these, render2.mjs ignores them
DEFAULT_CAM = dict(tactical=dict(az=0.50, dyK=0.95, fov=34, radK=1.85),
                   three_quarter=dict(az=0.85, dyK=0.30, fov=36, radK=1.45),
                   over_shoulder=dict(az=0.12, dyK=0.14, fov=30, radK=1.05),
                   cut_in=dict(az=0.60, dyK=0.26, fov=44, radK=0.55),
                   arc=dict(az=0.00, dyK=0.22, fov=38, radK=1.15))


def camera_block(cam):
    pr = DEFAULT_CAM[cam.get("type", "three_quarter")]
    rad0 = float(cam.get("rad", 8.0))
    rad1 = float(cam.get("rad1", rad0))
    az0 = float(cam.get("az", pr["az"]))
    az1 = float(cam.get("az1", az0))
    return dict(az0=az0, az1=az1, rad0=rad0, rad1=rad1,
                dy0=float(cam.get("dy", rad0 * pr["dyK"])),
                dy1=float(cam.get("dy1", rad1 * pr["dyK"])),
                fov0=float(cam.get("fov", pr["fov"])),
                fov1=float(cam.get("fov1", cam.get("fov", pr["fov"]))),
                shake=0.0)


beats = []
for i, c in enumerate(cl):
    spec = beat_spec[i]
    w0 = (c["words"][0]["start"] if c.get("words") else c["start"])
    beats.append(dict(t0=c["start"], t1=c["end"], text=c["text"], words=c["words"],
                      device="none", cam=spec["cam"], annot=spec["annot"],
                      visual_prompt=PROMPTS[i],
                      subject=dict(actor="ball", ease="smooth",
                                   speed_curve=[0.0, 0.35, 0.75, 1.0]),
                      camera=camera_block(spec["cam"]),
                      pose="stand", poses=[dict(t=round(float(w0), 3), pose="stand")],
                      overlay={}))

look = {
    "v2": True,
    "id": "003-curveball-spin-drop",
    "format": {"width": 1080, "height": 1920, "fps": 30, "dur": round(words["total"], 3)},
    "draft": False,
    "quality": {"shadows": True, "antialias": True},
    "light": {"hemi": 1.05, "key": 3.1, "fill": 1.0, "rim": 2.1},
    "res": "fhd",
    "runtime": {"name": "fast", "min": 28, "max": 32, "words": 80},
    "res": "fhd",
    "runtime": {"name": "fast", "min": 28, "max": 32, "words": 80},
    "caption": {"size": 0.038, "y": 0.855, "emphasis":
                ["MAGIC", "BACKSPIN", "SNAP", "2000", "BEND", "DROP", "LATE", "LOW"]},
    "set": {
        "scale": 1.0,
        "mat": {"size": [16, 24], "colour": "#1b2e49", "grid": "#3a608c", "cell": 1.0},
        "table": {"enabled": True, "colour": "#4a3626"},
        "walls": [],
        "props": [
            {"kind": "mound", "at": [0, 8.2], "r": 1.5, "h": 0.2, "colour": "#cfd6e2"},
            {"kind": "plate", "at": [0, -2.0], "colour": "#eef2f8"},
        ],
    },
    "actors": [
        {"id": "ball", "kind": "sphere", "radius": 0.16, "seams": True,
         "colour": "#f4f6fa", "seamColour": "#d8455a",
         "path": REAL, "t0": 6.4, "t1": 31.2, "ease": "smooth", "loop": False,
         "spin": [5.0, 11.0, 0.0]},
        {"id": "pitcher", "kind": "human", "colour": "#2f6f9f",
         "at": [0, 0, 8.4], "yaw": 3.14159, "pose": "windup",
         "poses": [{"t": 0.0, "pose": "windup"}, {"t": 7.3, "pose": "shoot"},
                   {"t": 8.8, "pose": "stand"}]},
        {"id": "batter", "kind": "human", "colour": "#b4453a",
         "at": [1.15, 0, -2.3], "yaw": -0.55, "pose": "stand",
         "poses": [{"t": 0.0, "pose": "stand"}, {"t": 23.8, "pose": "swing"},
                   {"t": 25.6, "pose": "stand"}]},
        {"id": "catcher", "kind": "human", "colour": "#3f7f5f",
         "at": [0.0, 0, -3.7], "yaw": 0.0, "pose": "crouch"},
    ],
    "beats": beats,
}
import hashlib

body = {k: v for k, v in look.items() if k != "lookHash"}
look["lookHash"] = hashlib.sha256(
    json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()[:16]
(OUT / "look.json").write_text(json.dumps(look, indent=1))
proj_out = PROJ / "look.json"
if proj_out.parent.exists():
    (PROJ / "look.v1.json").write_text(proj_out.read_text())
    proj_out.write_text(json.dumps(look, indent=1))
    print("wrote " + str(proj_out))
small = json.loads(json.dumps(look))
small["format"].update({"width": 540, "height": 960})
(OUT / "look_small.json").write_text(json.dumps(small, indent=1))
print("beats=%d dur=%.3f" % (len(beats), look["format"]["dur"]))
