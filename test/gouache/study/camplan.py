import numpy as np


def view(eye, aim, fovy, ratio=9 / 16):
    eye = np.array(eye, float)
    aim = np.array(aim, float)
    z = eye - aim
    z /= np.linalg.norm(z)
    up = np.array([0, 1, 0.0])
    x = np.cross(up, z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    s = np.tan(np.radians(fovy / 2))

    def proj(p):
        v = np.array(p, float) - eye
        cx = v @ x
        cy = v @ y
        cz = -(v @ z)
        if cz <= 0:
            return None
        return (0.5 + cx / (cz * s * ratio) * 0.5, 0.5 - cy / (cz * s) * 0.5, cz)

    return proj


cams = [
    ([0.04, 0.39, 1.80], [0.03, 0.335, -0.30], 37),
    ([0.015, 0.365, 1.40], [0.02, 0.325, -0.30], 37),
]
pts = {
    "head": [-0.055, 0.57, -0.29], "headtop": [-0.055, 0.68, -0.29], "chin": [-0.055, 0.46, -0.26],
    "shoulderL(screenL)": [-0.29, 0.33, -0.31], "shoulderR": [0.18, 0.33, -0.31],
    "mug": [-0.128, 0.05, -0.068], "table_far": [0, 0, -0.29], "table_mid": [0, 0, 0.1], "table_near": [0, 0, 0.45],
    "windowTL": [0.07, 0.69, -0.98], "windowBR": [0.46, 0.235, -0.98],
    "stove": [-0.33, 0.30, -0.75], "stoveL": [-0.49, 0.30, -0.75], "shelf": [-0.25, 0.62, -0.9],
    "lamp": [0.25, 0.22, -0.10], "lamp_base": [0.25, 0.0, -0.10],
    "bowl": [0.10, 0.05, 0.02], "plate": [-0.02, 0.03, 0.17], "jar": [0.18, 0.03, 0.25],
    "chairL": [-0.30, 0.5, -0.42], "chairR": [0.12, 0.5, -0.42], "beam": [0, 0.82, -0.62],
    "kettle": [-0.285, 0.55, -0.79], "herbs": [-0.15, 0.66, -0.55], "chili": [0.04, 0.68, -0.55],
    "pan": [-0.31, 0.71, -0.92],
}
for c in cams:
    proj = view(*c)
    print("CAM", c[0])
    for k, p in pts.items():
        q = proj(p)
        if q:
            print(f"  {k:20s} u={q[0]:.2f} v={q[1]:.2f} depth={q[2]:.2f}")
