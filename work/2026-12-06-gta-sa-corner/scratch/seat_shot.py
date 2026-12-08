"""Step 3's C1 proof IN SHOT: the walker seated in the passenger seat, rendered through shot
2's own delivered camera - the pose the film would draw if the sit were edited in today.

It renders look.tsx's LookSeat, which places carl_Drive0.glb exactly where edit.tsx would (car
centre from blocking.json, +0.35 x / -0.20 z, yaw + pi), and the car at its shot-2 place, with
shot 2's first camera.  Then it measures the two numbers C1 is about: the hip joint's height and
the soles' height, read back from the render's silhouette (soles = the lowest pixel, hip = the
pixel row of the hip joint projected through the same camera), plus the frame itself for the eye.

usage: python3 scratch/seat_shot.py            (write stills/look/LookSeat.png + print numbers)
"""
import json, math, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import numpy as np
import glbmesh
from _coupe import project

RAEA = "/workspace/tools/raea-dist/raea/bin/raea"
d = json.load(open(os.path.join(ROOT, "blocking.json")))
f0 = 330
c, car = d["cam"][f0], d["car"][f0]
lens = d["shots"][c["shot"]]["lens"]
out = os.path.join(ROOT, "stills", "look", "LookSeat.png")
r = subprocess.run([RAEA, "render", "look.tsx", "--composition", "LookSeat", "-o", out,
                    "--w", "720", "--h", "1280", "--frames", "1"],
                   cwd=ROOT, capture_output=True, text=True)
print([l for l in (r.stdout + r.stderr).splitlines() if "APPLIED" in l or "Error" in l][:2])
P = glbmesh.part_triangles(os.path.join(ROOT, "media", "cast", "carl_Drive0.glb")).reshape(-1, 3)
yaw = car[3] + math.pi
ca, sa = math.cos(yaw), math.sin(yaw)
bx, by, bz = car[0] + 0.35, 0.0, car[2] - 0.20   # blocking car = (x, y, zup); raea z = 72.0 + 0.20
W = np.array([(bx + p[0] * ca - p[2] * sa, by + p[1], bz - p[0] * sa - p[2] * ca) for p in P])
pr = [project(tuple(p), c["cam"], c["target"], lens) for p in W]
print("seat: car %.2f,%.2f  body world y %.3f .. %.3f (soles, crown)"
      % (car[0], car[2], W[:, 1].min(), W[:, 1].max()))
print("seat: projected crown px y %d, lowest px y %d, frame 720x1280"
      % (min(q[1] for q in pr), max(q[1] for q in pr)))
