import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500/src")
import render

out = Path("/workspace/test/gpt_amberlift/low7500_opt/experiments/grade_input.npz")
orig_grade = render.grade
saved = {}


def wrapper(a, t, proj, info):
    if not saved:
        m = None
        # recover camera matrix by probing proj? capture from render frame via closure not exposed.
        saved["a"] = a.copy()
        saved["t"] = t
        saved["cup"] = info["cup"]
        saved["cr"] = info["cr"]
        saved["up"] = info["up"]
    return orig_grade(a, t, proj, info)


# Instead of intercepting render.grade, capture camera from render.camera at target time
render.grade = wrapper
draw = render.build(1080)
f = 65
t = f / 30.0
eye, aim, fov = render.camera(t)
m, rays = render.view(eye, aim, fov, 1080 / 1920)
img = draw(t)
np.savez(out, a=saved["a"], t=saved["t"], m=m, cup=saved["cup"], cr=saved["cr"], up=saved["up"])
print("saved", out, saved["a"].shape, saved["a"].dtype, "m", m.shape)
