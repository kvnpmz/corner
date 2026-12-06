"""Solve material albedos so the rendered regions land on the spec's ten tones.

Model (measured, see evidence/scripts/calibrate.tsx + LIGHT.md):
  rendered_linear = albedo_linear * k(surface)          (Lambert, ToneMapping none)
  final_sRGB      = 0.90 * rendered_sRGB + 0.10 * grade  (the warm grade, 10 % of #FFD2A0)
so:   albedo_linear = srgb_to_lin((target - 0.1*grade)/0.9) / k

Usage: python3 palette_solve.py            print the table
       python3 palette_solve.py --correct  print a correction table from measured keys
"""
import json
import sys

GRADE = (1.0, 210 / 255, 160 / 255)
STRENGTH = 0.10


def lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def srgb(c):
    c = max(0.0, min(1.0, c))
    v = c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    return v


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


TONES = {
    "asphalt": ("55524B", 3.60),
    "pavement": ("9C9384", 3.60),
    "dirt": ("B99A63", 3.60),
    "foliage": ("4E6A33", 2.90),
    "stucco": ("D8C7A6", 3.10),
    "skyUp": ("5C8FC4", 1.00),
    "skyHorizon": ("C6D3D6", 1.00),
    "skin": ("8A5A3B", 2.30),
    "shirt": ("E4DFD2", 2.60),
    "denim": ("3F5675", 2.40),
}


def solve(hexv, k):
    t = hexrgb(hexv)
    pre = [(c / 255.0 - STRENGTH * g) / (1 - STRENGTH) for c, g in zip(t, GRADE)]
    alb = [lin(max(0.0, p * 255)) / k for p in pre]
    if "sky" in hexv or True:
        pass
    return alb


if __name__ == "__main__":
    rows = {}
    for name, (h, k) in TONES.items():
        alb = solve(h, k)
        if name.startswith("sky"):
            alb = [lin(c) for c in hexrgb(h)]  # unlit: exact
        rows[name] = alb
        s = tuple(round(srgb(a) * 255) for a in alb)
        print("%-11s target #%s k=%.2f  albedo lin (%.4f %.4f %.4f)  srgb (%.3f %.3f %.3f)  #%02X%02X%02X"
              % (name, h, k, *alb, *[srgb(a) for a in alb], *s))
    with open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/albedo.json", "w") as f:
        json.dump(rows, f, indent=1)
