"""The warm grade: #FFD2A0 soft-lit over the whole frame at 12 % strength.

Soft light leaves black where it is (out(0) = 0) and tints the mids and highs, which is
what the era's orange cast does; a straight blend would flood the darks and flatten the
frame. Also answers `--pre HEX`: the pre-grade colour that lands on HEX after the grade.

usage: python3 src/grade.py IN.png OUT.png [--pre RRGGBB]
"""
import sys
import numpy as np
from PIL import Image

TINT = np.array([242.0, 234.0, 224.0]) / 255.0  # #F2EAE0 (neutral-warm, overcast)
A = 0.05


def softlight(v, g):
    d = np.where(v < 0.25, ((16 * v - 12) * v + 4) * v, np.sqrt(np.clip(v, 0, None)))
    return np.where(g <= 0.5, v - (1 - 2 * g) * v * (1 - v), v + (2 * g - 1) * (d - v))


def grade(arr):
    v = arr / 255.0
    out = (1 - A) * v + A * softlight(v, TINT.reshape((1, 1, 3)))
    return np.clip(np.round(out * 255), 0, 255).astype(np.uint8)


def pre(target):
    t = np.array(target) / 255.0
    out = []
    for i in range(3):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            v = (1 - A) * mid + A * softlight(np.array(mid), np.array(TINT[i]))
            if v < t[i]:
                lo = mid
            else:
                hi = mid
        out.append(round((lo + hi) / 2 * 255))
    return out


if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "--pre":
        h = sys.argv[4].lstrip("#")
        tgt = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
        print("#%02X%02X%02X" % tuple(pre(tgt)))
    else:
        src, dst = sys.argv[1], sys.argv[2]
        img = np.asarray(Image.open(src).convert("RGB"))
        Image.fromarray(grade(img)).save(dst, "PNG")
