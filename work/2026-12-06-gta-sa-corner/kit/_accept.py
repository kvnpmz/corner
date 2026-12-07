"""_accept.py - geometric acceptance checks that can be read off scene/scene.json.

Not a gate (kit/measure.py is owned elsewhere); a traceable readout for R1, R2, R4, R7, R9.
Run: python3 kit/_accept.py
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, "scene", "scene.json")))

j = D["junction"]
blocks = [p for p in D["placed"] if p["kind"] == "block"]
# R1: the facade gap and any block crossing the junction strip
cross = [b["name"] for b in blocks
         if b["y"] - b["sy"] / 2 < j["y1"] - 0.01 and b["y"] + b["sy"] / 2 > j["y0"] + 0.01
         and abs(b["x"]) < 14]
left = sorted([(b["y"] - b["sy"] / 2, b["y"] + b["sy"] / 2) for b in blocks if b["x"] < 0])
south = max((e for (s, e) in left if e <= j["y0"] + 0.01), default=None)
north = min((s for (s, e) in left if s >= j["y1"] - 0.01), default=None)
print("R1 junction", j["y0"], j["y1"], "width", j["width"], "m")
print("   left facade: south block ends", south, "north block starts", north,
      "-> gap", round(north - south, 2) if (south and north) else None, "m")
print("   blocks crossing the strip:", cross)

# R2: chamfers
for c in D["chamfers"]:
    ang = math.degrees(math.atan2(c["normal"][1], c["normal"][0]))
    print("R2 chamfer %-12s width %.2f m normal %.1f deg  recess %.2f  door %s"
          % (c["name"], c["width"], ang, c["recess"], c.get("door")))

# R4/R9: depth bands relative to the shot-1 camera (forma x, y)
CAM1 = (-6.0, 76.8)
props = [p for p in D["placed"] if p.get("prop") or p["kind"] in ("palm", "block", "sideblock")]
def band(x, y):
    d = math.hypot(x - CAM1[0], y - CAM1[1])
    return "near" if d < 10 else ("mid" if d <= 30 else "far"), d

kinds = {}
for p in D["placed"]:
    if not p.get("prop"):
        continue
    b, d = band(p["x"], p["y"])
    # in front of the camera and inside the ~30 deg shot-1 cone towards (-7.3, 83.4)
    ang = math.degrees(math.atan2(p["y"] - CAM1[1], p["x"] - CAM1[0]))
    if d < 42 and 84 < ang < 118:
        kinds.setdefault(p["name"].rstrip("0123456789_"), set()).add(b)
print("R4 distinct prop kinds in the shot-1 band:", len(kinds), sorted(kinds))

palms = [p for p in D["placed"] if p["kind"] == "palm"]
pb = {}
for p in palms:
    b, d = band(p["x"], p["y"])
    pb[b] = pb.get(b, 0) + 1
print("R9 palms by depth band from shot 1's camera:", pb)

# R7: vehicles
for v in D["vehicles"]:
    print("R7 vehicle %-12s x %.2f y %.2f lane %s %s" % (v["name"], v["x"], v["y"], v["lane"],
          ("dist %.2f wheels %s" % (v["distance_to_chamfer"], v.get("wheels_x")))
          if "distance_to_chamfer" in v else ""))
