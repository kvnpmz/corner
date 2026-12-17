import sys
import numpy as np

sys.path.insert(0, "/workspace/test/gpt_amberlift/low7500/src")
import scene
from model import A, rad, rx, ry, rz

US = np.arange(0.0, 1.0, 0.05)
ts = 2.154 - US * 0.76
# scalar action values
cups = []
crs = []
ups = []
for tt in ts:
    a = scene.action(float(tt))
    cups.append(a["cup"])
    crs.append(a["cr"])
    ups.append(a["up"])
cups = np.array(cups)
crs = np.array(crs)
ups = np.array(ups)
print("sample action cup", cups[0], "cr0", crs[0])
# test rotation matrix expectations
yaw, pitch, roll = -10.3, 12.7, -2.1
print("rx@rz", (rx(pitch) @ rz(roll)))
# compare with my M for scalar
cy, sy = np.cos(rad(yaw)), np.sin(rad(yaw))
cp, sp = np.cos(rad(pitch)), np.sin(rad(pitch))
cr_, sr_ = np.cos(rad(roll)), np.sin(rad(roll))
M = np.array([[cr_, -sr_, 0], [cp * sr_, cp * cr_, -sp], [sp * sr_, sp * cr_, cp]])
R = np.array(
    [
        cy * M[0] + sy * M[2],
        M[1],
        -sy * M[0] + cy * M[2],
    ]
)
print("R diff", np.abs(R - (ry(yaw) @ rx(pitch) @ rz(roll))).max())

from bench_grade_opt import action_vectors

# can't import due to execution? avoid main guard? module runs main only if __main__, ok
cupv, crv, upv, _, _ = action_vectors(ts)
print("cup vec sample", cupv[0], "diff", np.abs(cupv - cups).max())
print("up diff", np.abs(upv - ups).max())
print("cr diff", np.abs(crv - crs).max())
# test transform orientation
x = np.random.default_rng(0).uniform(0, 1, (4, 5, 3)).astype("f")
M4 = np.array([[0.5, 0, 0, 0.1], [0, 0.6, 0, 0.2], [0, 0, 0.7, 0.3]], dtype=np.float64)
y = __import__("cv2").transform(x, M4)
print("transform out dtype", y.dtype, y.shape)
exp = x * np.array([0.5, 0.6, 0.7], "f") + np.array([0.1, 0.2, 0.3], "f")
print("transform diff", np.abs(y - exp).max())
