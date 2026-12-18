"""steps 5/6 check, read from blocking.json + the pose glbs (not from blocking.py's own numbers).
usage: python3 evidence/ground_facing_check.py
 - sunk: street.ground_top(x, sculta y) - (block y + min vertex y of the drawn pose glb), every
   frame the actor is drawn (crowd: all frames; walker: man_visible frames on his feet)
 - facing: drawn bearing (-yaw) vs travel bearing over +/-3 frames, every Walk frame."""
import json, math, os, sys
sys.path.insert(0, "kit")
import glbmesh, street
b = json.load(open("blocking.json"))
cache = {}
def miny(g, p):
    if (g, p) not in cache:
        cache[(g, p)] = float(glbmesh.part_triangles("media/cast/%s_%s.glb" % (g, p)).reshape(-1, 3)[:, 1].min())
    return cache[(g, p)]
def sunk(g, e):
    x, y, z = e["pos"]
    return street.ground_top(x, -z) - (y + miny(g, e["pose"]))
worst = {}
for nm, seq in b["crowd"].items():
    g = b["cast"][nm]["glb"]
    s = [sunk(g, e) for e in seq]
    worst[nm] = (max(s), min(s))
s = [sunk("carl", m) for f, m in enumerate(b["man"]) if b["cam"][f]["man_visible"] and m["clip"] in ("Stand", "Walk", "Reach")]
worst["walker"] = (max(s), min(s))
for k, (hi, lo) in worst.items():
    print("%-7s max sunk %+.4f m  (min %+.4f)  %s" % (k, hi, lo, "PASS" if hi <= 0.002 else "FAIL"))
errs = []
W = [f for f, m in enumerate(b["man"]) if m["clip"] == "Walk"]
for f in W:
    a, c = b["man"][max(f - 3, W[0])]["pos"], b["man"][min(f + 3, W[-1])]["pos"]
    trav = math.degrees(math.atan2(c[0] - a[0], -(c[2] - a[2])))   # compass bearing, sculta
    drawn = 180.0 - math.degrees(b["man"][f]["yaw"])   # render-verified: face = raea (sin, cos)
    errs.append(abs((drawn - trav + 180) % 360 - 180))
for nm in ("carl", "rosa2"):
    q = b["crowd"][nm]; a, c = q[0]["pos"], q[-1]["pos"]
    trav = math.degrees(math.atan2(c[0] - a[0], -(c[2] - a[2])))
    e = abs((180.0 - math.degrees(q[0]["yaw"]) - trav + 180) % 360 - 180)
    print("crowd %-6s facing error %.1f deg  %s" % (nm, e, "PASS" if e <= 12 else "FAIL"))
print("walk frames %d..%d  max |drawn facing - travel| %.2f deg  %s" % (W[0], W[-1], max(errs), "PASS" if max(errs) <= 12 else "FAIL"))
