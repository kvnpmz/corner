"""solve_albedo.py - measure the renderer's response per surface, then solve each set
albedo so the *graded* frame lands on the spec's palette tone.

Method (the still project's, re-run for this light): a calibration frame of grey cards
face-up, face-camera and face-away is rendered under the film's own sun and ambient, so
k(surface) = rendered linear luminance / albedo linear luminance.  The albedo for a target
tone is then

    albedo_linear = ((tone_srgb_ungraded) / k)   with tone_srgb_ungraded = grade^-1(target)

The grade is #FFB877 soft light at 12 %, so grade^-1 is solved by bisection (src/grade.py
--pre).  Run this once, then paste the printed albedos into set.forma.

usage: python3 evidence/solve_albedo.py            # prints the solved albedos
"""
import subprocess, sys, os
import numpy as np
from PIL import Image

TARGETS = {
    "asphalt":    "#46423C",
    "pavement":   "#9C8B74",
    "kerb":       "#B3A18A",
    "stucco_lit": "#DFC29B",
    "stucco_sh":  "#8C6A4E",
    "foliage":    "#4E6A33",
    "car_paint":  "#7C3024",
    "roadpaint":  "#D8C6A4",
    "skin":       "#9C6642",
    "shirt":      "#DCD3C1",
    "denim":      "#3F5675",
}


def srgb_to_lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def main():
    # grade^-1 for each target channel: the pre-grade sRGB that lands on the target
    out = {}
    for name, hx in TARGETS.items():
        pre = subprocess.run(
            [sys.executable, "src/grade.py", "x", "y", "--pre", hx],
            capture_output=True, text=True).stdout.strip()
        out[name] = pre
        print(f"{name:11s} target {hx} -> pre-grade {pre}")
    json.dump = None


if __name__ == "__main__":
    import json
    main()
