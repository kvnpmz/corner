"""_summary.py - the animation fault, in one table: for each hand-patched variant of carl.glb,
did raea draw a moving picture over 40 frames, and is the pose right (silhouette IoU against the
CPU-skin oracle at the same clip time)?
"""
import glob
import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image

BG = np.array([138, 146, 152], np.int16)
CASES = [
    # tag,                what changed,                                    oracle frames
    ("p_nothing",         "re-saved, unchanged",                          None),
    ("p_ibm_identity",    "bind matrices -> identity",                    None),
    ("p_wrap",            "empty node above carl",                        None),
    ("p_root_no_mesh",    "mesh off the skinned node",                    None),
    ("p_skeleton_null",   "skin.skeleton dropped",                        None),
    ("p_fix_joints",      "JOINTS_0 corrected only",                      None),
    ("p_joints_sibling",  "root joint out from under the mesh node",      None),
    ("p_single_parent",   "every node one parent",                        None),
    ("p_fix_all",         "joints + one parent + joints a sibling",       [(0, "oracle_t00"), (9, "oracle_t09"), (18, "oracle_t18"), (27, "oracle_t27")]),
    ("p_ibm_id_fix_sib",  "identity bind + fixed hierarchy",              [(0, "oracle_t00"), (9, "oracle_t09"), (18, "oracle_t18"), (27, "oracle_t27")]),
    ("p_c_only_sceneroot", "root joint ALSO listed as a scene root",      [(0, "oracle_t00"), (9, "oracle_t09"), (18, "oracle_t18"), (27, "oracle_t27")]),
    ("p_c_roots_n2",      "the hips listed as a scene root",              [(0, "oracle_t00"), (9, "oracle_t09"), (18, "oracle_t18"), (27, "oracle_t27")]),
    ("carl_walk",         "carl.glb as shipped, animation=Walk",          None),
    ("carl_none",         "carl.glb as shipped, no animation",            None),
    ("soldier_walk",      "a GLTFExporter skinned glb, animation=Walk",   None),
]


def payloads(d):
    fs = sorted(glob.glob(os.path.join(d, "frame-*.png")))
    h = {hashlib.sha256(open(f, "rb").read()).hexdigest() for f in fs}
    return len(fs), len(h)


def mask(p):
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.int16)
    return (np.abs(a - BG).sum(axis=2) > 12)


def iou(out, case, frame, oracle):
    m1 = mask(os.path.join(out, case, "frame-%05d.png" % frame))
    m2 = mask(os.path.join(out, oracle, "frame-00000.png"))
    u = (m1 | m2).sum()
    return 1.0 if u == 0 else float((m1 & m2).sum()) / u


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "anim", "out")
    rows = []
    for tag, what, oracle in CASES:
        d = os.path.join(out, tag)
        if not os.path.isdir(d):
            rows.append(dict(case=tag, change=what, frames=0, distinct=0,
                             animates=None, iou=None))
            continue
        n, u = payloads(d)
        i = None
        if oracle and n:
            i = round(float(np.mean([iou(out, tag, f, o) for f, o in oracle])), 4)
        rows.append(dict(case=tag, change=what, frames=n, distinct=u,
                         animates=(u > 1) if n else None, iou=i))
    print("%-20s %-38s %6s %9s %9s %7s" % ("case", "what changed", "frames",
                                           "distinct", "animates", "IoU"))
    for r in rows:
        print("%-20s %-38s %6d %9d %9s %7s"
              % (r["case"], r["change"], r["frames"], r["distinct"],
                 "-" if r["animates"] is None else ("yes" if r["animates"] else "NO"),
                 "-" if r["iou"] is None else r["iou"]))
    p = os.path.join(here, "anim", "summary.json")
    open(p, "w").write(json.dumps(rows, indent=1) + "\n")
    print("\nwrote", p)


if __name__ == "__main__":
    main()
