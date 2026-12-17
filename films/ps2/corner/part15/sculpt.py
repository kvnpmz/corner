"""One-time sculpt of Gus's head on the vertices of the study's head.

    sh part15/run part15/sculpt.py

The study's head (`renzo.npz`) is a reduced cut of the MakeHuman CC0 base mesh under a mix of
sculpt targets.  This tool first rebuilds that mix and checks that every one of the 1,650 head
vertices is found again exactly, which gives the base-mesh vertex behind each head vertex.  It
then applies Gus's own mix to the same base mesh and reads his head off the same vertices.
Topology, map coordinates, neck loop and expression shapes are the study's, so the grown
throat, the collar join and the skeleton are shared; the face is his.

Reads the local MakeHuman data and `media/cast_part15/renzo.npz`; writes
`media/cast_part15/gus.npz`.  Rendering never needs MakeHuman.
"""
import collections
import hashlib
import warnings
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
CAST = ROOT / "media/cast_part15"
MH = Path("/workspace/tools/makehuman/makehuman/data")

# The study's man (Afterrain `body.SCULPT`).
STUDY = {
    "macrodetails/caucasian-male-young": 0.82,
    "macrodetails/caucasian-male-old": 0.10,
    "macrodetails/african-male-young": 0.08,
    "macrodetails/universal-male-young-maxmuscle-averageweight": 0.58,
    "head/head-square": 0.55,
    "head/head-age-incr": 0.13,
    "chin/chin-width-incr": 0.64,
    "chin/chin-prominent-incr": 0.5,
    "chin/chin-height-decr": 0.22,
    "nose/nose-hump-incr": 0.24,
    "nose/nose-width2-incr": 0.22,
    "mouth/mouth-scale-horiz-incr": 0.20,
    "mouth/mouth-angles-up": 0.12,
    "nose/nose-point-down": 0.16,
    "cheek/l-cheek-bones-incr": 0.4, "cheek/r-cheek-bones-incr": 0.4,
    "eyes/l-eye-bag-incr": 0.23, "eyes/r-eye-bag-incr": 0.23,
}

# Gus: a broader, rounder, heavier head with a strong brow, a wide short nose, a full mouth
# and a deep cleft chin.  The eyes keep the study's proportions so the lids close as fitted.
GUS = {
    "macrodetails/caucasian-male-young": 0.60,
    "macrodetails/caucasian-male-old": 0.22,
    "macrodetails/african-male-young": 0.18,
    "macrodetails/universal-male-young-maxmuscle-averageweight": 0.40,
    "macrodetails/universal-male-young-averagemuscle-maxweight": 0.22,
    "head/head-round": 0.50,
    "head/head-fat-incr": 0.30,
    "head/head-scale-horiz-incr": 0.18,
    "forehead/forehead-temple-incr": 0.30,
    "eyebrows/eyebrows-trans-forward": 0.55,
    "eyebrows/eyebrows-trans-down": 0.25,
    "chin/chin-width-incr": 0.50,
    "chin/chin-bones-incr": 0.45,
    "chin/chin-cleft-incr": 0.60,
    "chin/chin-height-incr": 0.18,
    "nose/nose-scale-horiz-incr": 0.45,
    "nose/nose-nostrils-width-incr": 0.40,
    "nose/nose-point-up": 0.25,
    "nose/nose-volume-incr": 0.30,
    "nose/nose-scale-vert-decr": 0.20,
    "mouth/mouth-scale-horiz-incr": 0.35,
    "mouth/mouth-lowerlip-volume-incr": 0.40,
    "mouth/mouth-upperlip-volume-incr": 0.25,
    "mouth/mouth-dimples-in": 0.25,
    "cheek/l-cheek-volume-incr": 0.40, "cheek/r-cheek-volume-incr": 0.40,
    "cheek/l-cheek-bones-decr": 0.15, "cheek/r-cheek-bones-decr": 0.15,
    "ears/l-ear-scale-incr": 0.25, "ears/r-ear-scale-incr": 0.25,
}


def load_obj(path):
    v, groups, group = [], collections.defaultdict(list), "all"
    for line in open(path):
        if line.startswith("v "):
            v.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("g "):
            group = line.split()[1]
        elif line.startswith("f "):
            groups[group].append([int(t.split("/")[0]) - 1 for t in line.split()[1:]])
    return np.array(v, float), groups


def target(name):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        d = np.loadtxt(MH / "targets" / (name + ".target"), comments="#", ndmin=2)
    if d.size == 0:
        return np.zeros(0, int), np.zeros((0, 3))
    return d[:, 0].astype(int), d[:, 1:4]


def head_space(v, groups, mix):
    """The sculpted base mesh in head space: metres, eye centres on the x axis at z = 0.07."""
    p = v.copy()
    for name, weight in mix.items():
        index, delta = target(name)
        p[index] += weight * delta
    eye = p[np.unique(np.array(groups["helper-l-eye"]).ravel())]
    o = (eye.min(0) + eye.max(0)) / 2
    return 0.1 * (p - [0, o[1], o[2] - 0.70]), 0.1 * abs(o[0])


def main():
    v, groups = load_obj(MH / "3dobjs/base.obj")
    study = dict(np.load(CAST / "renzo.npz"))
    theirs, eye = head_space(v, groups, STUDY)
    error, vertex = cKDTree(theirs).query(study["base"])
    assert error.max() < 1e-8 and len(set(vertex)) == len(vertex), error.max()
    assert abs(eye - study["eye"][0]) < 1e-9 and study["eye"][1] == 0 and abs(study["eye"][2] - 0.07) < 1e-12
    ours, eye = head_space(v, groups, GUS)
    base = ours[vertex]
    # The mouth interior of the study sits behind its lips; carry it to where his lips are.
    x, y, z = study["base"].T
    lips = (abs(x) < 0.022) & (abs(y + 0.0695) < 0.008) & (z > 0.083)
    assert 20 < lips.sum() < 200, lips.sum()
    shift = (base[lips] - study["base"][lips]).mean(0) * 1000
    shift[0] = 0.0
    out = dict(study, base=base, eye=np.array([eye, 0.0, 0.07]), mouth=shift)
    np.savez_compressed(CAST / "gus.npz", **out)
    moved = np.linalg.norm(base - study["base"], axis=1) * 1000
    print("vertices", len(base), "moved mm: mean %.2f, largest %.2f" % (moved.mean(), moved.max()))
    print("eye half-spacing mm: study %.2f, Gus %.2f" % (study["eye"][0] * 1000, eye * 1000))
    print("mouth interior shift mm", shift.round(2), "from", int(lips.sum()), "lip vertices")
    print("neck loop moved mm, largest %.2f" % moved[study["edge"]].max())
    print("width mm: study %.1f, Gus %.1f" % (np.ptp(study["base"][:, 0]) * 1000, np.ptp(base[:, 0]) * 1000))
    print("RESULT sculpt gus.npz", hashlib.sha256((CAST / "gus.npz").read_bytes()).hexdigest()[:16])


if __name__ == "__main__":
    main()
