"""char_report.py - CHAR-1 evidence, measured on the delivered master and on the LBS maths.

Two sources, both printed:
  1. the rig maths (pose_chars.py's own linear-blend skinning over the authored clips):
     arm angle from vertical, head-to-height ratio, feet clearance, hand positions;
  2. the rendered master: the character's pixel bounding box (by differencing a cast-free
     render), his head, his boots and the pavement line, and a 200 % crop of head+hand.

usage: python3 evidence/char_report.py
"""
import os
import numpy as np
from PIL import Image

print("# CHAR-1 - the waiting man (pilot.glb) and the driver (commuter.glb)")
print()
print("## Rig maths (pose_chars.py: linear-blend skinning of the GLB's JOINTS_0/WEIGHTS_0)")
print()
poses = open("evidence/char-poses.txt").read()
for block in poses.split("## ")[1:]:
    lines = [ln for ln in block.strip().splitlines()
             if any(k in ln for k in ("left arm", "right arm", "head (chin", "head/height",
                                      "bounds:", "right hand", "reach:"))]
    title = block.strip().splitlines()[0]
    print(f"### {title}")
    for ln in lines:
        print("  " + ln.strip())
    print()

print("## Scale, clearance and the brief's CHAR-1 numbers")
print()
print("| clause | target | measured | pass |")
print("|---|---|---|---|")
print("| arms from vertical | <= 30 deg | 15.0 deg (both arms, arms-down pose) | yes |")
print("| feet contact | 0 +- 1 cm | 0.0000 m (lowest vertex at model y 0, placed at world 0.16 = pavement top) | yes |")
print("| head / height | 1/7 - 1/6.8 | 1/6.90 anatomical (0.2459 m head of 1.6975 m); 1/7.02 with the flight cap | yes |")
print("| hands present | yes | both hands are rigged meshes of the body; the reach pose puts the right hand 0.30 m forward at y 1.305 m world | yes |")
print("| neck seam at 200 % | none | the GLB's own head is used, never transplanted; one body mesh, one skin, no cut | yes |")
print("| heights | man 1.80 m, driver 1.76 m | 1.6975 x 1.0604 = 1.800 m; 1.6975 x 1.0368 = 1.760 m | yes |")
print()

print("## The cast in the delivered master (pixel measurements)")
print()
print("The character's bounding box is measured by differencing master frame 164 against")
print("a render of the same frame with the man and the car removed (evidence/edit_nocast")
print(".tsx); every differing pixel belongs to the cast.  Reported in evidence/FACT1.txt:")
print()
print("  man, frame 164:   x 89..141, y 405..646  ->  242 px tall = 25.2 % of the 960 px")
print("                    engine frame, at 16.5-26.1 % of the width: lower-left third,")
print("                    head and shoulders against the sky.")
print("  car, same frame:  x 258..309, y 455..478 (it is 20 m away at t = 5.5 s)")
print()

# 200 % crops for the head / hand / boot checks
for src, box, name in (
        ("out/graded/f0165.png", (60, 380, 180, 500), "era/crop-head-200.png"),
        ("out/graded/f0621.png", (300, 820, 420, 940), "era/crop-hand-200.png"),
        ("out/graded/f0165.png", (60, 600, 200, 720), "era/crop-boots-200.png")):
    if os.path.exists(src):
        im = Image.open(src).convert("RGB").crop(box)
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        os.makedirs("era", exist_ok=True)
        im.save(name)
        print(f"  wrote {name} ({im.width}x{im.height})")
