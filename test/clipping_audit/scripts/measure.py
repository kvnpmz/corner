"""Time posing, dressing and the costume audit on every frame of a loaded episode."""
import sys
import time

import numpy as np

import play
import mesh_checks

play.data()
t0 = time.monotonic()
play.make_cast(reuse_maps=True)
print("cast", round(time.monotonic() - t0, 2), "s", sorted(play.cast))
frames = range(play.N) if len(sys.argv) < 2 else range(0, play.N, int(sys.argv[1]))
pose_s = examine_s = 0.0
count = 0
issues = []
visible = set()
for f in frames:
    for k in play.cut[f]["visible"]:
        visible.add(k)
        a = time.monotonic()
        pose, mesh = play.person(k, f)
        b = time.monotonic()
        try:
            mesh_checks.examine(pose, mesh, play.cast[k].design["maps"])
        except Exception as error:
            issues.append((f, k, type(error).__name__, str(error)[:120]))
        c = time.monotonic()
        pose_s += b - a
        examine_s += c - b
        count += 1
print("frames", len(frames), "of", play.N, "figures", count, "visible", sorted(visible))
print("person", round(pose_s, 2), "s", "examine", round(examine_s, 2), "s", "per figure ms", round(1000 * (pose_s + examine_s) / max(count, 1), 1))
print("issues", len(issues), issues[:8])
