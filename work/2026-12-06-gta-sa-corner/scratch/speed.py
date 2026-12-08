"""D1's length comes from the clip's speed, and walking 0.68 m/s is, literally, a shuffle (B3's
own target for a walk is 1.25-1.45 m/s).  So the block walks at B3's 1.364 m/s and the clip plays
at the right PHASE for that speed: the cycle is 22 frames of stride, so 2 steps a second at 30 fps
means one baked frame every 1-2 film frames, not every 1 - the footfall rate follows the speed.
"""
import io
import sys

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()

# speed constant
s = s.replace("WALK_FRAMES = 22.0", "WALK_SPEED = 1.364              # B3's measured speed (m/s)\nWALK_FRAMES = 22.0", 1)
import re  # noqa: E402
s = re.sub(r"WALK_T = [0-9.]+[^\n]*", "WALK_T = %.3f                # route / 1.364 m/s" % 0.0, s, count=1)
s = s.replace("WALK_T = 0.000", "WALK_T = path_len(spline(PATH)) / WALK_SPEED", 1)
# pose phase: clip time = film time x speed / the clip's own speed
s = s.replace("it = max(0.0, t - 0.7) if si == 1 else 0.0",
              "it = max(0.0, t - 0.7) * (WALK_SPEED / (0.500 * 30.0 / 22.0)) if si == 1 else 0.0")
s = s.replace("            pos = path_point_linear(ROUTE, (t - 0.7) / WALK_T)",
              "            pos = path_point_linear(ROUTE, (t - 0.7) / WALK_T)", 1)
io.open(p, "w").write(s)
print("ok")
