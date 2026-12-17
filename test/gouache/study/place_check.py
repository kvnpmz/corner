"""Print screen positions of candidate set points with the current camera."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np
import stage
import set as scene

CAM = [0.0, 5.5]
pts = {
    "head": [-0.055, 0.565, -0.29], "headtop": [-0.055, 0.695, -0.29], "chin": [-0.055, 0.45, -0.25],
    "shL": [-0.265, 0.33, -0.31], "shR": [0.155, 0.33, -0.31],
    "mug": [-0.105, 0.06, -0.085], "handR": [0.09, 0.035, -0.04],
    "plate": [-0.11, 0.05, 0.17], "bowl": [0.14, 0.06, -0.02], "lamp": [0.24, 0.20, -0.12],
    "lamp_base": [0.24, 0.0, -0.12], "jar": [0.175, 0.05, 0.13],
    "winTL": [0.03, 0.75, -0.98], "winBR": [0.45, 0.26, -0.98],
    "stove_c": [-0.36, 0.30, -0.75], "stove_door": [-0.36, 0.25, -0.66],
    "shelf_c": [-0.30, 0.72, -0.90], "shelfL": [-0.48, 0.72, -0.90], "shelfR": [-0.13, 0.72, -0.90],
    "kettle": [-0.305, 0.56, -0.79], "pan": [-0.33, 0.84, -0.90],
    "herbs": [-0.24, 0.68, -0.57], "chili": [0.02, 0.68, -0.57],
    "beam": [0.0, 0.85, -0.58], "chairL": [-0.29, 0.55, -0.44], "chairR": [0.13, 0.55, -0.44],
    "table_far": [0, 0, -0.30], "table_near": [0, 0, 0.45],
}
for t in CAM:
    eye, aim, fov = scene.camera(t)
    proj = stage.view(eye, aim, fov, 9 / 16)[0]
    print("t", t, "eye", np.round(eye, 3))
    for k, p in pts.items():
        v = np.array([*p, 1.0])
        q = proj @ v
        q = q[:3] / q[3]
        u, vv = 0.5 + 0.5 * q[0], 0.5 - 0.5 * q[1]
        print(f"  {k:10s} u={u:5.2f} v={vv:5.2f}")
