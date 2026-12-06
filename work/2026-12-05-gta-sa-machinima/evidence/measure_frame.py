"""measure_frame.py - sample regions of a graded frame, compare to the palette targets,
find the character's bounding box by colour, and report the sky-band rows.

usage: python3 measure_frame.py IN.png [OUT.txt]
"""
import sys
import numpy as np
from PIL import Image

TARGETS = {
    "asphalt":   "#46423C",
    "pavement":  "#9C8B74",
    "kerb":      "#B3A18A",
    "stucco lit": "#DFC29B",
    "stucco shade": "#8C6A4E",
    "foliage":   "#4E6A33",
    "car paint": "#7C3024",
    "skin":      "#9C6642",
    "shirt":     "#DCD3C1",
    "denim":     "#3F5675",
    "road paint": "#D8C6A4",
}

def hex2rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float)

def dE76(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    def to_lab(c):
        c = (c / 255.0)
        c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722],
                      [0.0193, 0.1192, 0.9505]])
        xyz = M @ c
        xyz = xyz / np.array([0.95047, 1.0, 1.08883])
        d = 6 / 29
        f = np.where(xyz > d ** 3, np.cbrt(xyz), xyz / (3 * d * d) + 4 / 29)
        L = 116 * f[1] - 16
        a = 500 * (f[0] - f[1])
        b = 200 * (f[1] - f[2])
        return np.array([L, a, b])
    return float(np.linalg.norm(to_lab(a) - to_lab(b)))

def main():
    img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
    H, W = img.shape[:2]
    print(f"frame {W}x{H}")
    lines = ["# frame regions (9x9 mean), delta-E (CIE76) to the palette targets", ""]
    # sky band rows at x = W//2 (down the middle of the sky slot)
    for frac in (0.02, 0.20, 0.32, 0.40, 0.47):
        y = int(frac * H)
        c = img[max(0,y-4):y+5, W//2-4:W//2+5].reshape(-1, 3).mean(0)
        lines.append(f"sky row {frac:.2f} ({y}px): #{int(c[0]):02X}{int(c[1]):02X}{int(c[2]):02X}")
    lines.append("")
    # character mask: shirt/denim/skin/kerb-ish in the left half
    lab = img.copy()
    shirt, denim, skin = hex2rgb(TARGETS["shirt"]), hex2rgb(TARGETS["denim"]), hex2rgb(TARGETS["skin"])
    dd_s = np.linalg.norm(lab - shirt, axis=2)
    dd_d = np.linalg.norm(lab - denim, axis=2)
    dd_k = np.linalg.norm(lab - skin, axis=2)
    mask = (dd_s < 40) | (dd_d < 40) | (dd_k < 40)
    ys, xs = np.where(mask)
    if len(xs):
        lines.append(f"character-colour bbox: x {xs.min()}..{xs.max()} ({100*xs.min()/W:.0f}..{100*xs.max()/W:.0f}% w), "
                     f"y {ys.min()}..{ys.max()} ({100*ys.min()/H:.0f}..{100*ys.max()/H:.0f}% h), {len(xs)} px")
    else:
        lines.append("character-colour bbox: NOT FOUND")
    lines.append("")
    for name, hx in TARGETS.items():
        lines.append(f"{name:12s} target {hx}")
    print("\n".join(lines))
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write("\n".join(lines) + "\n")

if __name__ == "__main__":
    main()
