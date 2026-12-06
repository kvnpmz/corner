import numpy as np
from PIL import Image
import sys

img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float64)

def srgb_to_lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def lin_to_srgb(c):
    c = np.clip(c, 0, None)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055) * 255

def patch(x, y, r=6):
    p = img[y - r:y + r, x - r:x + r].reshape(-1, 3)
    return p.mean(axis=0)

if __name__ == "__main__":
    pts = eval(sys.argv[2]) if len(sys.argv) > 2 else {}
    for name, (x, y) in pts.items():
        c = patch(x, y)
        print("%-10s sRGB %3d %3d %3d   lin %.4f %.4f %.4f" % (name, c[0], c[1], c[2], *srgb_to_lin(c)))
