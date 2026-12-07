"""geom_audit.py - what the mesh is, in numbers, from a private copy of cast.py.

Read-only against the film tree (imports the copy in ./kit), writes nothing but stdout.

Everything here answers "how much of the pixel budget is spent where", which is the question
that decides what a v2 pass can afford:

  part split       tris per body part, and the share of the budget each takes
  face budget      tris whose centroid lies on the frontal band of the head, and the number of
                   rings/columns that cover the eyes, nose and mouth (i.e. how many facets a
                   feature can be)
  feature span     nose/chin/brow/lip projection in mm, as a length and as a fraction of head
                   height, per actor
  silhouette       head width / head height / head depth ratios, and the same for the
                   reference crop measured off the picture
  eye socket       the painted eye's extent in atlas px and in mm on the face, so "the eyes are
                   too big" is a number
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
import cast as C

ACTORS = [
    dict(name="carl", height=1.82, build="average", skin="dark",
         shirt="#C8C4B8", trousers="#38495E", hair="#1E1611", shoe="#241F1A", seed=3),
    dict(name="lenny", height=1.71, build="slim", skin="mid",
         shirt="#8E7C5A", trousers="#3E4A55", hair="#2A1D14", shoe="#2A241D", seed=7),
    dict(name="driver", height=1.76, build="heavy", skin="dark",
         shirt="#5A5F63", trousers="#2E3844", hair="#1A1310", shoe="#1F1B17", seed=11),
    dict(name="wes", height=1.79, build="average", skin="light",
         shirt="#A8A296", trousers="#3F5675", hair="#4A3524", seed=13),
    dict(name="rosa", height=1.66, build="slim", skin="light",
         shirt="#B8543E", trousers="#42474E", hair="#241810", shoe="#3A3028", seed=17),
]

PART_NAMES = ("head", "ear.L", "ear.R", "torso", "hips", "arm.L", "palm.L", "fingers.L",
              "thumb.L", "arm.R", "palm.R", "fingers.R", "thumb.R", "leg.L", "foot.L",
              "leg.R", "foot.R", "hair")


def parts_of(fig):
    """Parts as built, in build_mesh order; names are positional and documented above."""
    out = []
    for i, (V, F, UV, key) in enumerate(fig.parts):
        nm = PART_NAMES[i] if i < len(PART_NAMES) else "part%d" % i
        out.append((nm, len(F), key))
    return out


def frontal_tris(fig):
    """Tris of the head part whose centroid is on the frontal band (+-70 deg) and between the
    hairline and the chin: the facets that can carry a face."""
    V, F, _, _ = fig.parts[0]
    cen = V[F].mean(axis=1)
    y0 = fig.crown - 1.0 * fig.head_h
    y1 = fig.crown - 0.18 * fig.head_h
    band = np.abs(cen[:, 0]) < 0.62 * fig.head_h * 0.62   # frontal half-ish in x
    sel = (cen[:, 1] > y0) & (cen[:, 1] < y1) & band & (cen[:, 2] > 0)
    return int(sel.sum()), len(F)


def feature_spans(fig):
    """Forward projection of each feature against the cheek plane at the same rows."""
    V = fig.V
    head = V[:fig.head_verts]
    H = fig.head_h
    cr = fig.crown

    # x is in METRES, as in Figure.gcast(): the cheek reference plane sits 46 mm from the
    # midline (0.046 m), which is mid-cheek on a 169 mm wide head.
    def proj(yf, halfw, xlim):
        lo = cr - (yf + halfw) * H
        hi = cr - (yf - halfw) * H
        b = (head[:, 1] > lo) & (head[:, 1] < hi)
        centre = head[b & (np.abs(head[:, 0]) < xlim), 2]
        side = head[b & (np.abs(np.abs(head[:, 0]) - 0.046) < xlim), 2]
        if not len(centre) or not len(side):
            return 0.0
        return float(centre.max() - side.max())
    return dict(
        nose=proj(0.62, 0.045, 0.012),
        brow=proj(0.40, 0.028, 0.012),
        lip=proj(0.75, 0.025, 0.012),
        chin=proj(0.87, 0.030, 0.012),
    )


def eye_extent(fig):
    """The painted eye, in mm on the face and in atlas px.

    The eye is painted as an ellipse of half-width 0.060 head-units in the `x` of the atlas
    map (see cast.py, `op = (ex/0.060)**2 + ((yf-0.460)/0.027)**2`).  Convert to mm: x is
    sin(theta)**0.88 * hw, so at the eye column the head's own half width bounds it.
    """
    H = fig.head_h
    hw_at_eye = float(np.interp(0.462, C.YFS, C.HWS))
    eye_half = 0.060                      # head units, in x
    lid_half = 0.027                      # head units, in yf
    return dict(half_w_mm=eye_half * H * 1000.0, half_h_mm=lid_half * H * 1000.0,
                head_w_mm=2.0 * hw_at_eye * H * 1000.0,
                ratio=2 * eye_half / (2 * hw_at_eye),
                atlas_px_w=2 * 0.060 / 0.36 * 164.0)


def main():
    rows = []
    for a in ACTORS:
        fig = C.Figure(**a)
        fig.assemble()
        tot = len(fig.F)
        ps = parts_of(fig)
        ft, nh = frontal_tris(fig)
        fs = feature_spans(fig)
        ee = eye_extent(fig)
        rows.append((a["name"], tot, ps, ft, nh, fs, ee))
        if a["name"] != "carl":
            continue
        print("=== %s  H=%.2f m  head_h=%.3f m (%.1f mm)" % (a["name"], fig.h, fig.head_h,
                                                             fig.head_h * 1000))
        print("total tris %d   open edges %d" % (tot, fig.open_edges if hasattr(fig, "open_edges") else -1))
        acc = 0
        for nm, n, key in ps:
            acc += n
            print("  %-10s %4d tris  %5.1f %%   material %s" % (nm, n, 100.0 * n / tot, key))
        print("  check sum %d" % acc)
        print("head part %d tris; frontal band (face) %d tris = %.1f %% of all"
              % (ps[0][1], ft, 100.0 * ft / tot))
        print("nose proj %5.1f mm (%.3f head_h)   brow %5.1f  lip %5.1f  chin %5.1f"
              % (fs["nose"] * 1000, fs["nose"], fs["brow"] * 1000, fs["lip"] * 1000,
                 fs["chin"] * 1000))
        print("eye: painted half-width %.1f mm x half-height %.1f mm; head width %.1f mm; "
              "eye/head_w %.3f" % (ee["half_w_mm"], ee["half_h_mm"], ee["head_w_mm"], ee["ratio"]))
        print("eye atlas footprint: %.1f px wide in a 164 px face region" % ee["atlas_px_w"])
        # hair shell cover: how far down the skull the hair reaches at the front
        print("hairline yf at front %.3f  (= %.1f mm below the crown)"
              % (0.205, 0.205 * fig.head_h * 1000))
        print()

    print("=== all actors")
    print("%-7s %5s %6s %6s %6s %6s %6s" % ("actor", "tris", "nose", "brow", "lip", "chin", "face%"))
    for nm, tot, ps, ft, nh, fs, ee in rows:
        print("%-7s %5d %5.1f %6.1f %6.1f %6.1f %6.1f"
              % (nm, tot, fs["nose"] * 1000, fs["brow"] * 1000, fs["lip"] * 1000,
                 fs["chin"] * 1000, 100.0 * ft / tot))


if __name__ == "__main__":
    main()
