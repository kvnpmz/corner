"""Step 5 fixes: driver already in the car (D2), walk leg timed by the clip's own speed."""
import io
import math
import sys

sys.path.insert(0, "/workspace/work/2026-12-06-gta-sa-corner/kit")
import blocking as B  # noqa: E402

p = "/workspace/work/2026-12-06-gta-sa-corner/kit/blocking.py"
s = io.open(p).read()


def sub(old, new):
    global s
    assert s.count(old) == 1, (old[:60], s.count(old))
    s = s.replace(old, new)


sub("            drv = False\n            man_visible = False\n            car_visible = f >= 66",
    "            drv = True               # D2: he is ALREADY in the car, from frame 0\n"
    "            man_visible = False\n            car_visible = f >= 66")
sub("            elif t < 5.0:\n                clip = \"Walk\"\n"
    "                pos = path_point(PATH, (t - 0.7) / 4.3)",
    "            elif t < 0.7 + WALK_T:\n                clip = \"Walk\"\n"
    "                pos = path_point(PATH, (t - 0.7) / WALK_T)")
sub("            tang = heading_of(PATH, (t - 0.7) / 4.3) if clip == \"Walk\" else \\",
    "            tang = heading_of(PATH, (t - 0.7) / WALK_T) if clip == \"Walk\" else \\")
sub("WALK_FRAMES = 22.0               # A.WALK[\"cycle\"]: one stride, 0.500 m at 1.364 m/s\n",
    "WALK_FRAMES = 22.0               # A.WALK[\"cycle\"]: one stride, 0.500 m at 1.364 m/s\n"
    "# the walk leg takes as long as the clip walks it: PATH's length at 1.364 m/s\n"
    "# (the old 4.3 s typed for a 4.9 m route; the route measures 3.73 m)\n"
    "WALK_T = 1.0\n")
io.open(p, "w").write(s)

# compute and write WALK_T from the route, then re-write the file
B.WALK_T = 1.0
t = B.path_len(B.PATH) / (0.500 * 30.0 / 22.0)
s = io.open(p).read().replace("WALK_T = 1.0\n", "WALK_T = %.3f\n" % t, 1)
io.open(p, "w").write(s)
print("WALK_T %.3f s (route %.2f m at %.3f m/s)" % (t, B.path_len(B.PATH), 0.500 * 30 / 22))
