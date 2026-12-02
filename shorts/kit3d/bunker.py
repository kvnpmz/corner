"""Rebuilds the reference bunker set in Blender.

Palette (from the reference frames / style checklist):
  tan walls        #C8A76A
  white concrete   #E8E2D2
  grey walls       #77808A
  blue grid sky    #2E6FA8
  cyan grid lines  #7FD8FF

The set is a small tan bunker maze: a back wall with a doorway, a raised
parapet roof, a white concrete staircase on the left, grey cover blocks in
the courtyard, and a huge blue wireframe-grid backdrop above the horizon.
Hard sun from the upper right.

Run standalone:
  blender -b --factory-startup --python shorts/kit3d/bunker.py -- \
      --still out/bunker.png --cam 2.6 -8.5 2.7 --target 0.2 0.0 2.2 --lens 39
"""
from __future__ import annotations

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import common  # noqa: E402

TAN = "#C8A76A"
WHITE = "#E8E2D2"
GREY = "#77808A"
BLUE = "#2E6FA8"
CYAN = "#7FD8FF"
DARK = "#5C6169"

PALETTE = {"tan": TAN, "white": WHITE, "grey": GREY, "blue": BLUE, "cyan": CYAN}


def grid_sky(mat_blue, mat_cyan, y: float = 22.0, width: float = 90.0,
             height: float = 46.0, step: float = 2.4, radius: float = 0.028):
    """A blue wall with cyan wireframe lines, standing behind the set."""
    common.box("sky", (width, 0.2, height), (0.0, y, height / 2.0 - 2.0), mat_blue)
    half_w, half_h = width / 2.0, height / 2.0
    n = int(width / step)
    for i in range(n + 1):
        x = -half_w + i * step
        common.cylinder("grid_v%d" % i, radius, height, (x, y - 0.15, height / 2.0 - 2.0),
                        mat_cyan, rotation=(math.pi / 2, 0.0, 0.0), vertices=6)
    m = int(height / step)
    for j in range(m + 1):
        z = -2.0 + j * step
        common.cylinder("grid_h%d" % j, radius, width, (0.0, y - 0.15, z),
                        mat_cyan, rotation=(0.0, math.pi / 2, 0.0), vertices=6)


def build(*, with_soldier: bool = False, soldier_path: str | None = None,
          blue_pose: str = "aim"):
    common.reset()
    tan = common.material("tan", TAN, 0.72)
    white = common.material("white", WHITE, 0.62)
    grey = common.material("grey", GREY, 0.7)
    dark = common.material("dark", DARK, 0.65)
    blue = common.material("sky_blue", BLUE, 0.85)
    cyan = common.material("sky_cyan", CYAN, 0.4, emission=1.6)

    common.world("#A8C4D8", 0.4)
    common.sun((-0.42, 0.55, -0.72), strength=4.2, angle=1.2)

    # Courtyard floor.
    common.box("floor", (46.0, 46.0, 0.4), (0.0, 0.0, -0.2), tan)

    # Back wall with a doorway: two tan piers and a grey door recess.
    common.box("back_left", (9.0, 0.9, 3.6), (-6.6, 6.4, 1.8), tan)
    common.box("back_right", (10.4, 0.9, 3.6), (5.8, 6.4, 1.8), tan)
    common.box("door_head", (3.4, 0.9, 1.1), (0.2, 6.4, 3.05), tan)
    common.box("door", (2.6, 0.35, 2.5), (0.2, 6.0, 1.25), grey)

    # Raised parapet / roof slab over the back wall.
    common.box("roof", (20.6, 3.4, 0.55), (0.2, 7.4, 3.78), tan, bevel=0.04)
    common.box("roof_lip", (20.6, 0.4, 0.55), (0.2, 5.75, 4.08), white, bevel=0.03)

    # Side wall making the corridor on the right, closer to camera.
    common.box("right_wall", (0.8, 12.0, 3.2), (8.6, 1.2, 1.6), tan)
    common.box("right_cover", (0.5, 4.2, 2.0), (8.1, -2.4, 1.0), grey, bevel=0.04)

    # White concrete staircase on the left, climbing to the parapet.
    steps = 7
    for i in range(steps):
        common.box("step_%d" % i, (4.6, 1.05, 0.34),
                   (-6.2, 2.5 - i * 1.05, 0.17 + i * 0.34), white, bevel=0.02)
    common.box("stair_side", (0.5, 8.2, 2.5), (-8.6, 0.2, 1.25), white, bevel=0.03)
    common.box("stair_landing", (4.6, 2.0, 0.36), (-6.2, 6.0, 2.55), white, bevel=0.03)

    # Grey cover blocks in the courtyard.
    common.box("cover_a", (2.2, 1.2, 1.35), (3.2, 2.0, 0.675), grey, bevel=0.06)
    common.box("cover_b", (1.3, 1.1, 0.95), (1.0, 3.4, 0.475), dark, bevel=0.05)

    grid_sky(blue, cyan)

    if with_soldier and soldier_path:
        import soldier  # noqa: E402

        soldier.place(soldier_path, location=(-3.1, 3.4, 1.55), yaw=2.35,
                      pose=blue_pose, colour="#2457D8")

    return {"palette": PALETTE}


def build_matched(layout_path: str, width: int, height: int, cam_loc, target, lens,
                  soldier_path: str | None = None, soldier_scale: float = 1.0):
    """Build the set from a decoded reference layout (layout.py JSON)."""
    import json

    import plate

    common.reset()
    mats = {name: common.material(name, colour, plate.ROUGHNESS.get(name, 0.7))
            for name, colour in plate.COLOUR.items()}
    mats["rim"] = common.material("rim", "#2B2A26", 0.8)
    common.world("#A8C4D8", 0.4)
    common.sun((-0.42, 0.55, -0.72), strength=4.2, angle=1.2)

    # Invisible-ish backstops so no void shows outside the decoded regions.
    common.box("floor_all", (70.0, 70.0, 0.3), (0.0, 8.0, -0.15), mats["tan"])
    common.box("sky_all", (90.0, 0.2, 50.0), (0.0, 40.0, 20.0), mats["blue"])

    cam = common.camera(cam_loc, target, lens=lens)
    with open(layout_path, encoding="utf-8") as f:
        layout = json.load(f)
    plate.build(layout, cam, width, height, mats)

    if soldier_path and layout.get("soldier"):
        import soldier

        bbox = layout["soldier"]["bbox"]
        cx = (bbox[0] + bbox[2]) / 2.0
        cy = (bbox[1] + bbox[3]) / 2.0
        h_frac = max(0.05, bbox[3] - bbox[1])
        loc, right, up, back, f, _, _ = plate.camera_basis(cam, width, height)
        f_px = f
        dist = f_px * 1.75 / (h_frac * height)
        d = ((cx * width - width / 2) / f_px) * right - ((cy * height - height / 2) / f_px) * up - back
        pos = loc + d.normalized() * dist
        pos.z = 0.0
        soldier.place(soldier_path, location=tuple(pos), yaw=math.pi, scale=soldier_scale)
    return cam


def main() -> int:
    still = common.arg("--still")
    cam = [float(x) for x in (common.arg("--cam") or "2.6 -8.5 2.7").split()]
    target = [float(x) for x in (common.arg("--target") or "0.2 0.0 2.2").split()]
    lens = float(common.arg("--lens") or 39.0)
    width = int(common.arg("--width") or 720)
    height = int(common.arg("--height") or 1280)
    layout = common.arg("--layout")
    glb = common.arg("--soldier")
    if layout:
        build_matched(layout, width, height, cam, target, lens, glb)
    else:
        build()
        common.camera(cam, target, lens=lens)
    common.render(still, width, height, samples=24)
    print("STEP ok bunker still", still)
    return 0


if __name__ == "__main__":
    sys.exit(main())
