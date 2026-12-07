"""proportions.py - the FIGURE's silhouette ratios, from the mesh, which is where they are set.

At 41-73 px of head in the delivered film the face is 2-9 px of detail, so what the viewer
actually reads is proportion: how wide the shoulders are against the head, whether the arms
touch the torso, whether the legs are two tubes with a gap. Those are mesh facts, so they are
measured on the mesh.

Reported, all against head height (the unit a viewer perceives):
  head w/h, head d/h         the head's own box
  shoulder width             the widest x anywhere on the body
  hip width                  the widest x of the trouser loft
  arm gap                    the minimum horizontal distance between the arm's inner surface
                             and the torso's outer surface
  leg gap                    the minimum horizontal distance between the two legs' inner
                             surfaces, at the crotch and at the knee
  arm length to fingertip, hand size
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
import cast as C

fig = C.Figure(name="carl", height=1.82, build="average", skin="dark",
               shirt="#C8C4B8", trousers="#38495E", hair="#1E1611", shoe="#241F1A", seed=3)
H = fig.h
hh = fig.head_h
names = ("head", "ear.L", "ear.R", "torso", "hips", "arm.L", "palm.L", "fingers.L", "thumb.L",
         "arm.R", "palm.R", "fingers.R", "thumb.R", "leg.L", "foot.L", "leg.R", "foot.R", "hair")
P = {nm: (fig.parts[i][0], fig.parts[i][1]) for i, nm in enumerate(names)}

head = P["head"][0]
hw = head[:, 0].max() - head[:, 0].min()
hd = head[:, 2].max() - head[:, 2].min()
print("head  w %.3f m  d %.3f m  h %.3f m   w/h %.3f   d/h %.3f"
      % (hw, hd, hh, hw / hh, hd / hh))

sh = max(P[k][0][:, 0].max() for k in ("torso", "arm.L", "arm.R"))
hip = P["hips"][0][:, 0].max() - P["hips"][0][:, 0].min()
print("shoulder width %.3f m = %.2f head widths   hip width %.3f m = %.2f head widths"
      % (2 * sh, 2 * sh / hw, hip, hip / hw))


def min_gap(A, B):
    """Smallest horizontal distance between two point sets in the x-y plane, at comparable
    heights (an arm beside a torso, not a hand below it)."""
    best = 9.9
    for y in np.linspace(max(A[:, 1].min(), B[:, 1].min()),
                         min(A[:, 1].max(), B[:, 1].max()), 24):
        a = A[np.abs(A[:, 1] - y) < 0.012]
        b = B[np.abs(B[:, 1] - y) < 0.012]
        if not len(a) or not len(b):
            continue
        # inner edge of the arm (smallest |x|) vs outer edge of the torso (largest |x|)
        ai = np.abs(a[:, 0]).min()
        bo = np.abs(b[:, 0]).max()
        best = min(best, ai - bo)
    return best


gap_r = min_gap(P["arm.R"][0], P["torso"][0])
gap_l = min_gap(P["arm.L"][0], P["torso"][0])
print("arm/torso gap  R %+.3f m  L %+.3f m  (negative = the arm is inside the torso silhouette)"
      % (gap_r, gap_l))

for ylab, yf in (("crotch", 0.46), ("knee", 0.28), ("ankle", 0.07)):
    y = yf * H
    L = P["leg.L"][0]
    R = P["leg.R"][0]
    a = L[np.abs(L[:, 1] - y) < 0.015]
    b = R[np.abs(R[:, 1] - y) < 0.015]
    if len(a) and len(b):
        print("leg gap at %-7s (y %.2f m): %+.3f m  (left inner %.3f, right inner %.3f)"
              % (ylab, y, a[:, 0].min() - b[:, 0].max(), a[:, 0].min(), b[:, 0].max()))

hand = P["fingers.R"][0]
print("fingertip y %.3f m = %.2f of height (the reference's is ~0.44)"
      % (hand[:, 1].min(), hand[:, 1].min() / H))
print("hand+fingers block: %.0f mm tall, %.0f mm wide"
      % ((P["palm.R"][0][:, 1].max() - hand[:, 1].min()) * 1000,
         (P["palm.R"][0][:, 0].max() - P["palm.R"][0][:, 0].min()) * 1000))

# torso depth against width: a PS2 actor is slab-sided, a modern one is barrel-chested
tor = P["torso"][0]
tw = tor[:, 0].max() - tor[:, 0].min()
td = tor[:, 2].max() - tor[:, 2].min()
print("torso  w %.3f  d %.3f   depth/width %.2f" % (tw, td, td / tw))

# the shirt hem: where the vest stops, as a fraction of height
print("shirt hem y %.3f m = %.3f of height; trouser top %.3f"
      % (tor[:, 1].min(), tor[:, 1].min() / H, P["hips"][0][:, 1].max() / H))
