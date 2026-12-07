"""actor_diff.py - how different are the five actors' heads, in numbers.

The brief says "all five actors pass G-CAST". G-CAST checks tris, 1/7, feet, nose, ears, seam,
hair normals, arm hang - every one of which is identical by construction, because all five are
one head function with three build weight sets and four skin ramps. This measures the part the
gate does not: do the five heads differ anywhere a viewer could see.

Metric: for each pair of actors, the max |delta| in the head half-width profile (as a fraction
of head width) and in the atlas's face region (per-pixel max channel difference), plus whether
they share a hairline.
"""
import itertools
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
import cast as C

ACTORS = [
    ("carl", dict(height=1.82, build="average", skin="dark", shirt="#C8C4B8",
                  trousers="#38495E", hair="#1E1611", shoe="#241F1A", seed=3)),
    ("lenny", dict(height=1.71, build="slim", skin="mid", shirt="#8E7C5A",
                   trousers="#3E4A55", hair="#2A1D14", shoe="#2A241D", seed=7)),
    ("driver", dict(height=1.76, build="heavy", skin="dark", shirt="#5A5F63",
                    trousers="#2E3844", hair="#1A1310", shoe="#1F1B17", seed=11)),
    ("wes", dict(height=1.79, build="average", skin="light", shirt="#A8A296",
                 trousers="#3F5675", hair="#4A3524", shoe="#2A241D", seed=13)),
    ("rosa", dict(height=1.66, build="slim", skin="light", shirt="#B8543E",
                  trousers="#42474E", hair="#241810", shoe="#3A3028", seed=17)),
]

prof, face, deps = {}, {}, {}
for nm, kw in ACTORS:
    fig = C.Figure(name=nm, **kw)
    V, F, _, _ = fig.parts[0]
    # half-width profile of the head part: max |x| per row, normalised
    # one row of the head loft = one of the 28 crown..collar rings, in build order
    NC = C.NC
    hw = []
    for r in range(len(V) // NC):
        s = V[r * NC:(r + 1) * NC]
        hw.append(np.abs(s[:, 0]).max())
    hw = np.array(hw)
    prof[nm] = hw / hw.max()
    # depth profile: the front-most z on the midline (|x| < 4 mm) per ring - the profile view
    dep = []
    for r in range(len(V) // NC):
        s = V[r * NC:(r + 1) * NC]
        mid = s[np.abs(s[:, 0]) < 0.004]
        dep.append(mid[:, 2].max() if len(mid) else s[:, 2].max())
    dep = np.array(dep)
    deps[nm] = dep - dep.max() if len(dep) else dep
    img = fig.atlas()
    x0, y0, x1, y1 = (int(round(v * 256)) for v in C.REG["face"])
    face[nm] = img[y0:y1, x0:x1, :3]

print("pairwise head difference (max over rows of |d half-width| / head width):")
names = [n for n, _ in ACTORS]
rows = {}
for a, b in itertools.combinations(names, 2):
    d = np.abs(prof[a][:min(len(prof[a]), len(prof[b]))] - prof[b][:min(len(prof[a]), len(prof[b]))])
    rows[(a, b)] = float(d.max())
for (a, b), v in sorted(rows.items(), key=lambda kv: -kv[1])[:8]:
    print("  %-7s vs %-7s  %.4f" % (a, b, v))
allv = np.array(list(rows.values()))
print("  max %.4f  median %.4f  (a row of the 34-column ring is 1/34 = 0.029 wide)" % (allv.max(), np.median(allv)))
print()
print("pairwise DEPTH profile difference (max |d midline z| in mm, head 260 mm):")
for a, b in itertools.combinations(names, 2):
    d = np.abs(deps[a][:min(len(deps[a]), len(deps[b]))] - deps[b][:min(len(deps[a]), len(deps[b]))])
    if d.max() * 260 > 0.5:
        print("  %-7s vs %-7s  %.1f mm" % (a, b, d.max() * 260))
print()
print("pairwise FACE atlas difference (max channel delta over the face region, 0-1):")
for a, b in itertools.combinations(names, 2):
    d = np.abs(face[a] - face[b]).max()
    m = np.abs(face[a] - face[b]).mean()
    if d > 0.05:
        print("  %-7s vs %-7s  max %.3f  mean %.3f" % (a, b, d, m))
print()
print("same painting? (identical face region between two actors means one face wearing five skins)")
for a, b in itertools.combinations(names, 2):
    da = np.abs(face[a] - face[b]).mean()
    if da < 0.02:
        print("  %-7s vs %-7s  mean %.4f  -> SAME FACE, different tint" % (a, b, da))
