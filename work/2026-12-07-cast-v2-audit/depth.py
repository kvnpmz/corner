"""depth.py - the torso's DEPTH profile: front-to-back thickness at each height, as a fraction
of the torso's own height, so it can be compared with a reference silhouette.

"Too light / narrow" is a mass claim. Girth (mass.py) shows the chest, waist and hips are within
a few cm of the mean adult male, and the thighs are FATTER than average - so the fault is not
girth. The remaining candidate is depth: a slab-sided torso reads thin in 3/4 and from the side,
which is how the film shows the man most of the time.

Reported: torso depth/width at chest, waist and hip height, plus the max depth of the whole
figure against its max width (the side silhouette's aspect).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
import cast as C

fig = C.Figure(name="carl", height=1.82, build="average", skin="dark",
               shirt="#C8C4B8", trousers="#38495E", hair="#1E1611", shoe="#241F1A", seed=3)
H = fig.h
NAMES = ("head", "ear.L", "ear.R", "torso", "hips", "arm.L", "palm.L", "fingers.L", "thumb.L",
         "arm.R", "palm.R", "fingers.R", "thumb.R", "leg.L", "foot.L", "leg.R", "foot.R", "hair")
P = {nm: fig.parts[i][0] for i, nm in enumerate(NAMES)}

def box(part, yf, band=0.02):
    s = P[part][np.abs(P[part][:, 1] - yf * H) < band]
    if len(s) < 4:
        return None
    return (s[:, 0].max() - s[:, 0].min()) * 100, (s[:, 2].max() - s[:, 2].min()) * 100

print("torso section (width x depth, cm) and depth/width:")
for yf, nm in ((0.790, "chest, shoulder shelf"), (0.760, "chest"), (0.700, "ribcage"),
               (0.660, "waist"), (0.600, "waist, low"), (0.545, "hem")):
    b = box("torso", yf)
    if b:
        print("  y %.3f  %-22s %5.1f x %5.1f   d/w %.2f" % (yf, nm, b[0], b[1], b[1] / b[0]))
for yf, nm in ((0.520, "hips"), (0.490, "hips, widest"), (0.460, "seat")):
    b = box("hips", yf)
    if b:
        print("  y %.3f  %-22s %5.1f x %5.1f   d/w %.2f" % (yf, nm, b[0], b[1], b[1] / b[0]))

fig.assemble()
V = fig.V
print()
print("whole figure: max width %.1f cm, max depth %.1f cm -> side/front aspect %.2f"
      % ((V[:, 0].max() - V[:, 0].min()) * 100, (V[:, 2].max() - V[:, 2].min()) * 100,
         (V[:, 2].max() - V[:, 2].min()) / (V[:, 0].max() - V[:, 0].min())))
# reference target for comparison: the mean adult male's chest is 100 cm round and 22 cm deep,
# width 32 cm -> d/w 0.69. Waist 86 round, 20 deep, 29 wide -> 0.69.
print("reference adult male: chest d/w ~0.69, waist d/w ~0.69")
