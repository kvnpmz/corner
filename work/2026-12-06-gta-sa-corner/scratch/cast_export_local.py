"""cast_export.py - turn a Figure into a rigged, animated GLB, and record its measurements.

The skeleton is written as glTF nodes with inverse bind matrices; the skin is two-bone linear
blend.  Clips are authored as joint rotations in radians at a handful of times, so a rebuild
gives byte-identical animation (NFR-1) and a pose can be inspected as numbers rather than as a
picture.

Clips: "Idle" (arms at the sides, a slow breath), "Stand" (the wait), "Reach" (the hand out to
the car door), "Drive" (hands on a wheel), "Walk" (six keys, stepped, never a T-pose).

usage: python3 kit/cast_export.py
"""
import io
import json
import math
import os
import sys

import numpy as np
from PIL import Image

# SCRATCH COPY of kit/cast_export.py (S8 owns that file).  This copy adds CPU-baked static
# poses so raea can show a walk cycle without relying on skin playback; it imports the
# project's own cast/glb modules from kit/.
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "kit"))
import glb
from cast import BONES, Figure, face_normals
OUT = os.path.join(ROOT, "media", "cast")


def rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def quat_from_mat(R):
    tr = R[0, 0] + R[1, 1] + R[2, 2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        w = 0.25 * s
        x = (R[2, 1] - R[1, 2]) / s
        y = (R[0, 2] - R[2, 0]) / s
        z = (R[1, 0] - R[0, 1]) / s
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = math.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2]) * 2
        w = (R[2, 1] - R[1, 2]) / s
        x = 0.25 * s
        y = (R[0, 1] + R[1, 0]) / s
        z = (R[0, 2] + R[2, 0]) / s
    elif R[1, 1] > R[2, 2]:
        s = math.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2]) * 2
        w = (R[0, 2] - R[2, 0]) / s
        x = (R[0, 1] + R[1, 0]) / s
        y = 0.25 * s
        z = (R[1, 2] + R[2, 1]) / s
    else:
        s = math.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1]) * 2
        w = (R[1, 0] - R[0, 1]) / s
        x = (R[0, 2] + R[2, 0]) / s
        y = (R[1, 2] + R[2, 1]) / s
        z = 0.25 * s
    return np.array([x, y, z, w])


# joint rotations per clip: {bone: (x, y, z) degrees}, and an optional root translation.
# Arms are brought DOWN from the rest pose (the mesh is built arms-down already, so these are
# small): a held stance is wedges of rotation, not a T-pose.
CLIPS = {
    "Idle": {
        "length": 3.0,
        "keys": [
            (0.0, {"chest": (1.5, 0, 0), "head": (-1, 1.5, 0),
                   "upperarm.L": (2, 0, -3), "upperarm.R": (2, 0, 3),
                   "forearm.L": (3, 0, -2), "forearm.R": (3, 0, 2)}),
            (1.5, {"chest": (3.0, 0, 0), "head": (-0.4, 1.5, 0),
                   "upperarm.L": (3.2, 0, -3.4), "upperarm.R": (3.2, 0, 3.4),
                   "forearm.L": (4, 0, -2), "forearm.R": (4, 0, 2)}),
            (3.0, {"chest": (1.5, 0, 0), "head": (-1, 1.5, 0),
                   "upperarm.L": (2, 0, -3), "upperarm.R": (2, 0, 3),
                   "forearm.L": (3, 0, -2), "forearm.R": (3, 0, 2)}),
        ],
    },
    "Stand": {
        "length": 6.0,
        "keys": [
            (0.0, {"hips": (0, 0, 1.5), "chest": (2, 0, -1), "head": (-2, -8, 1),
                   "upperarm.L": (4, 0, -5), "upperarm.R": (5, 0, 4),
                   "forearm.L": (8, 0, -3), "forearm.R": (6, 0, 2),
                   "thigh.L": (0, 0, -2), "thigh.R": (-3, 0, 2)}),
            (2.0, {"hips": (0, 0, 1.0), "chest": (3, 0, -1), "head": (-1, -14, 1),
                   "upperarm.L": (5, 0, -5.5), "upperarm.R": (6, 0, 4),
                   "forearm.L": (9, 0, -3), "forearm.R": (7, 0, 2),
                   "thigh.L": (0, 0, -2), "thigh.R": (-3, 0, 2)}),
            (4.2, {"hips": (0, 0, 2.0), "chest": (1, 0, -1), "head": (-3, -2, 1),
                   "upperarm.L": (3, 0, -4), "upperarm.R": (4, 0, 4.5),
                   "forearm.L": (7, 0, -3), "forearm.R": (5, 0, 2),
                   "thigh.L": (0, 0, -2), "thigh.R": (-3, 0, 2)}),
            (6.0, {"hips": (0, 0, 1.5), "chest": (2, 0, -1), "head": (-2, -8, 1),
                   "upperarm.L": (4, 0, -5), "upperarm.R": (5, 0, 4),
                   "forearm.L": (8, 0, -3), "forearm.R": (6, 0, 2),
                   "thigh.L": (0, 0, -2), "thigh.R": (-3, 0, 2)}),
        ],
    },
    "Reach": {
        "length": 4.0,
        "keys": [
            (0.0, {"hips": (0, 0, 1.5), "chest": (2, 0, -1), "head": (-2, -8, 1),
                   "upperarm.R": (5, 0, 4), "forearm.R": (6, 0, 2)}),
            (1.2, {"hips": (0, -4, 1.0), "chest": (4, -10, -2), "head": (-4, -34, 2),
                   "upperarm.R": (-24, -18, 16), "forearm.R": (-34, 0, 6),
                   "hand.R": (0, -14, 0),
                   "upperarm.L": (3, 0, -3), "forearm.L": (5, 0, -2)}),
            (2.6, {"hips": (0, -4, 1.0), "chest": (5, -11, -2), "head": (-5, -38, 2),
                   "upperarm.R": (-30, -24, 18), "forearm.R": (-20, 0, 4),
                   "hand.R": (-6, -20, 4),
                   "upperarm.L": (3, 0, -3), "forearm.L": (5, 0, -2)}),
            (4.0, {"hips": (0, -4, 1.0), "chest": (5, -11, -2), "head": (-5, -38, 2),
                   "upperarm.R": (-30, -24, 18), "forearm.R": (-20, 0, 4),
                   "hand.R": (-6, -20, 4),
                   "upperarm.L": (3, 0, -3), "forearm.L": (5, 0, -2)}),
        ],
    },
    "Drive": {
        "length": 2.0,
        "keys": [
            (0.0, {"chest": (6, 0, 0), "head": (-4, 6, 0),
                   "upperarm.L": (-62, 12, -14), "forearm.L": (-42, 0, -6),
                   "upperarm.R": (-62, -12, 14), "forearm.R": (-42, 0, 6),
                   "thigh.L": (72, 0, -4), "shin.L": (-78, 0, 0),
                   "thigh.R": (72, 0, 4), "shin.R": (-78, 0, 0)}),
            (1.0, {"chest": (7, 0, 0), "head": (-5, 8, 0),
                   "upperarm.L": (-63, 12, -14), "forearm.L": (-43, 0, -6),
                   "upperarm.R": (-63, -12, 14), "forearm.R": (-43, 0, 6),
                   "thigh.L": (72, 0, -4), "shin.L": (-78, 0, 0),
                   "thigh.R": (72, 0, 4), "shin.R": (-78, 0, 0)}),
            (2.0, {"chest": (6, 0, 0), "head": (-4, 6, 0),
                   "upperarm.L": (-62, 12, -14), "forearm.L": (-42, 0, -6),
                   "upperarm.R": (-62, -12, 14), "forearm.R": (-42, 0, 6),
                   "thigh.L": (72, 0, -4), "shin.L": (-78, 0, 0),
                   "thigh.R": (72, 0, 4), "shin.R": (-78, 0, 0)}),
        ],
    },
    "Walk": {
        "length": 1.2,
        "keys": [
            (0.0, {"thigh.L": (22, 0, 0), "shin.L": (-8, 0, 0), "thigh.R": (-20, 0, 0),
                   "shin.R": (16, 0, 0), "upperarm.L": (-18, 0, -4), "upperarm.R": (18, 0, 4),
                   "chest": (2, 0, 1)}),
            (0.3, {"thigh.L": (8, 0, 0), "shin.L": (-4, 0, 0), "thigh.R": (4, 0, 0),
                   "shin.R": (2, 0, 0), "upperarm.L": (-6, 0, -4), "upperarm.R": (6, 0, 4),
                   "chest": (3, 0, 0)}),
            (0.6, {"thigh.L": (-20, 0, 0), "shin.L": (16, 0, 0), "thigh.R": (22, 0, 0),
                   "shin.R": (-8, 0, 0), "upperarm.L": (18, 0, -4), "upperarm.R": (-18, 0, 4),
                   "chest": (2, 0, -1)}),
            (0.9, {"thigh.L": (4, 0, 0), "shin.L": (2, 0, 0), "thigh.R": (8, 0, 0),
                   "shin.R": (-4, 0, 0), "upperarm.L": (6, 0, -4), "upperarm.R": (-6, 0, 4),
                   "chest": (3, 0, 0)}),
            (1.2, {"thigh.L": (22, 0, 0), "shin.L": (-8, 0, 0), "thigh.R": (-20, 0, 0),
                   "shin.R": (16, 0, 0), "upperarm.L": (-18, 0, -4), "upperarm.R": (18, 0, 4),
                   "chest": (2, 0, 1)}),
        ],
    },
}

# The rigid skin swings the arms into long blades at the shoulder (the low-poly arm has only
# a handful of rings), so every clip holds the arms at the sides.  The read is carried by the
# legs and by the body's travel, which is what a 2004 street character did at this distance.
for _clip in CLIPS.values():
    for _k in _clip["keys"]:
        for _nm in ("upperarm.L", "upperarm.R", "forearm.L", "forearm.R", "hand.L", "hand.R"):
            if _nm in _k[1]:
                _k[1][_nm] = (0, 0, 3 if _nm.endswith("R") else -3)

NAMES = [b[0] for b in BONES]
PARENT = [b[1] for b in BONES]


def export(fig, path, atlas_path):
    fig.assemble()
    bad, horiz = fig.manifold_check()
    w = glb.Writer()
    tex = w.add_texture(open(atlas_path, "rb").read(), os.path.basename(atlas_path))
    mat_skin = w.material("skin", (1, 1, 1, 1), tex)
    # one primitive per material band, all sharing the skin
    prims = []
    for mi, key in enumerate(("skin", "shirt", "trousers", "hair", "shoe")):
        sel = np.where(fig.FM == mi)[0]
        if not len(sel):
            continue
        tri = fig.F[sel]
        # flatten to one corner per triangle: the era is flat-shaded, and an index that is
        # unique per corner is the only way to carry a face normal through a glTF vertex
        corn = tri                                   # (n_tri, 3) vertex ids
        cv = fig.V[corn.reshape(-1)]
        triN = np.repeat(fig.N[sel], 3, axis=0)
        prim = {
            "P": cv,
            "N": triN,
            "UV": fig.UV[corn.reshape(-1)],
            "IDX": np.arange(len(cv)).reshape(-1, 3),
            "MAT": w.material(key, (1, 1, 1, 1), tex),
            "C": np.ones((len(cv), 4), np.float32),
        }
        W = fig.W[corn.reshape(-1)]
        J = fig.J[corn.reshape(-1)]
        # pack to exactly two influences
        order = np.argsort(-W, axis=1)[:, :2]
        j0 = np.take_along_axis(J, order, 1)
        w0 = np.take_along_axis(W, order, 1)
        s = w0.sum(axis=1, keepdims=True)
        w0 = w0 / np.maximum(s, 1e-6)
        n = len(cv)
        prim["J"] = np.stack([j0[:, 0], j0[:, 1], np.zeros(n, np.uint8),
                              np.zeros(n, np.uint8)], 1).astype(np.uint8)
        prim["W"] = np.stack([w0[:, 0], w0[:, 1], np.zeros(n), np.zeros(n)], 1).astype(np.float32)
        prims.append(prim)
    mesh = w.mesh(fig.name, prims)

    # ---- skeleton nodes: root node carries the mesh + skin, joints are its children
    root = {"name": fig.name, "mesh": mesh, "children": [], "skin": 0}
    joints = list(range(1, 1 + len(BONES)))
    for i, nm in enumerate(NAMES):
        node = {"name": nm}
        # each joint sits at its rest position relative to its parent: without these the
        # skeleton collapses to the origin and a clip can only spin the whole body
        if PARENT[i] is None:
            node["translation"] = [0, 0, 0]
        else:
            pi = NAMES.index(PARENT[i])
            node["translation"] = [round(float(fig.bone_pos[i][k] - fig.bone_pos[pi][k]), 6)
                                   for k in range(3)]
        root["children"].append(joints[i])
        w.js["nodes"].append(node)
    w.js["nodes"].insert(0, root)
    w.js["scenes"][0]["nodes"] = [0]
    # re-index: node i+1 is joint i; its children are its bone children
    for i, nm in enumerate(NAMES):
        kids = [joints[j] for j, p in enumerate(PARENT) if p == nm]
        w.js["nodes"][joints[i]]["children"] = kids
    # the mesh's node transform is identity, so joint bind matrices are in figure space
    ibm = []
    for i, (nm, parent, _) in enumerate(BONES):
        M = np.eye(4)
        M[:3, 3] = -fig.bone_pos[i]
        ibm.append(M)
    acc = np.array(ibm, np.float32).reshape(len(BONES), 16)
    # glTF wants column-major
    acc = acc.reshape(len(BONES), 4, 4).transpose(0, 2, 1).reshape(len(BONES), 16)
    w.js["skins"].append({"name": fig.name + "_rig", "joints": joints,
                          "inverseBindMatrices": w._acc(acc, 5126, "MAT4"),
                          "skeleton": joints[0]})

    # ---- clips
    for clip, spec in CLIPS.items():
        times, rots = [], []
        keys = spec["keys"]
        names = sorted({k for (_, d) in keys for k in d})
        samplers, channels = [], []
        for nm in names:
            bi = NAMES.index(nm)
            t = np.array([k[0] for k in keys], np.float32)
            q = []
            for (_, d) in keys:
                rx, ry, rz = d.get(nm, (0, 0, 0))
                R = rot("y", ry) @ rot("x", rx) @ rot("z", rz)
                q.append(quat_from_mat(R))
            q = np.array(q, np.float32)
            at = w._acc(t, 5126, "SCALAR", minmax=True)
            aq = w._acc(q, 5126, "VEC4")
            samplers.append({"input": at, "output": aq, "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1,
                             "target": {"node": joints[bi], "path": "rotation"}})
        w.js["animations"].append({"name": clip, "samplers": samplers, "channels": channels})

    size = w.save(path)
    return dict(verts=len(fig.V), tris=len(fig.F), bad_normals=bad, horiz=horiz,
                size=size, head_ratio=fig.head_h / fig.h, clip=spec_len(None))


def spec_len(_):
    return 0


def main():
    os.makedirs(OUT, exist_ok=True)
    actors = [
        dict(name="carl", height=1.82, build="average", skin="dark",
             shirt="#39434D", trousers="#2C3540", hair="#1E1611", shoe="#241F1A", seed=3),
        dict(name="lenny", height=1.71, build="slim", skin="mid",
             shirt="#6B6E66", trousers="#3E4A55", hair="#2A1D14", shoe="#2A241D", seed=7),
        dict(name="driver", height=1.76, build="heavy", skin="dark",
             shirt="#5A5F63", trousers="#2E3844", hair="#1A1310", shoe="#1F1B17", seed=11),
        dict(name="wes", height=1.79, build="average", skin="light",
             shirt="#8A9296", trousers="#3F5675", hair="#4A3524", shoe="#2A241D", seed=13),
        dict(name="rosa", height=1.66, build="slim", skin="light",
             shirt="#445060", trousers="#42474E", hair="#241810", shoe="#3A3028", seed=17),
    ]
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1]
    lines = []
    gcast_lines = []
    all_ok = True
    name_w = open(os.path.join(ROOT, "evidence", "cast-proportions.txt"), "w")
    for a in actors:
        if only and a["name"] != only:
            continue
        fig = Figure(**a)
        ap = os.path.join(OUT, a["name"] + "_atlas.png")
        img = fig.atlas()
        Image.fromarray((img * 255).astype(np.uint8)).save(ap)
        info = export(fig, os.path.join(OUT, a["name"] + ".glb"), ap)
        npose = export_poses(fig, a["name"], ap)
        fig.assemble()
        bad, horiz = fig.manifold_check()
        foot = fig.V[:, 1].min()
        V = fig.V
        w_head = float(V[:fig.head_verts, 0].max() - V[:fig.head_verts, 0].min())
        z_head = float(V[:fig.head_verts, 2].max() - V[:fig.head_verts, 2].min())
        sh_y = 0.79 * fig.h
        band = np.abs(V[:, 1] - sh_y) < 0.02
        w_sh = float(V[band, 0].max() - V[band, 0].min()) if band.any() else 0.0
        name_w.write("%s head w %.3f d %.3f h %.3f  shoulders %.3f  (head/sh %.2f)\n"
                     % (a["name"], w_head, z_head, fig.head_height, w_sh,
                        fig.head_height / max(1e-6, w_sh)))
        lines.append("%-7s tris %5d  head/height 1/%.2f  foot y %.4f  open-edges %d/%d  %.0f KB"
                     % (a["name"], info["tris"], fig.h / fig.head_height, foot, bad, horiz,
                        info["size"] / 1024))
        print(lines[-1] + "  poses %d" % npose)
        g = fig.gcast()
        checks = {
            "tris 1000-5000": 1000 <= g["tris"] <= 5000,
            "head 1/7": 6.85 <= g["head_ratio"] <= 7.15,
            "feet 0 +-1cm": abs(g["foot"]) <= 0.01,
            "nose modelled": g["nose_proj"] >= 0.015,
            "ears modelled": g["ear_out"] >= 0.005,
            "no neck seam": g["head_open"] == 0,
            "hair normals outward": g["hair_facing"] >= 0.5,
            "arms down (no T-pose)": g["arm_down"] >= 0.80,
        }
        ok = all(checks.values())
        gcast_lines.append(
            "%-7s tris %4d  head 1/%.2f  foot %.4f  nose %.3f m  ear %.3f m  arm-down %.2f  "
            "head-open %d  hair-facing %.2f  %s"
            % (a["name"], g["tris"], g["head_ratio"], g["foot"], g["nose_proj"], g["ear_out"],
               g["arm_down"], g["head_open"], g["hair_facing"], "PASS" if ok else "FAIL"))
        gcast_lines.append("        " + "  ".join("%s=%s" % (k, "y" if v else "N") for k, v in checks.items()))
        if not ok:
            failed = [k for k, v in checks.items() if not v]
            print("G-CAST FAIL %s: %s" % (a["name"], ", ".join(failed)))
            all_ok = False
    os.makedirs(os.path.join(ROOT, "evidence"), exist_ok=True)
    with open(os.path.join(ROOT, "evidence", "cast.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(ROOT, "evidence", "cast-gcast.txt"), "w") as f:
        f.write("\n".join(gcast_lines) + "\n")
    if not all_ok:
        return 1
    return 0





# ---------------------------------------------------------------- baked poses
# raea draws the base mesh and (in this build) does not pose the skin, so each clip is baked
# to a few static meshes here: the vertex positions are skinned on the CPU at a known time and
# exported without a skin.  A walk cycle is four of them; everything else is one.
POSE_SPECS = {"Walk": [0.0, 0.3, 0.6, 0.9], "Idle": [0.7], "Stand": [0.0],
              "Reach": [2.6], "Drive": [1.0]}
ACTOR_POSES = {"carl": ["Walk", "Idle", "Stand", "Reach", "Drive"],
               "rosa": ["Walk", "Idle"], "lenny": ["Idle"], "wes": ["Idle"],
               "driver": ["Drive"]}


def clip_rotations(clip, t):
    keys = CLIPS[clip]["keys"]
    rates = {}
    for i, (ta, da) in enumerate(keys):
        if i + 1 < len(keys):
            tb, db = keys[i + 1]
            if ta <= t <= tb and tb > ta:
                f = (t - ta) / (tb - ta)
                for nm in set(da) | set(db):
                    a = np.array(da.get(nm, (0, 0, 0)), float)
                    b = np.array(db.get(nm, (0, 0, 0)), float)
                    rates[nm] = a * (1 - f) + b * f
                return rates
    ta, da = keys[-1]
    return {nm: np.array(v, float) for nm, v in da.items()}


def pose_bone_matrices(clip, t):
    rots = clip_rotations(clip, t)
    worlds = []
    for i, (nm, parent, p) in enumerate(BONES):
        R = np.eye(4)
        rx, ry, rz = rots.get(nm, (0, 0, 0))   # degrees; rot() converts
        R[:3, :3] = rot("y", ry) @ rot("x", rx) @ rot("z", rz)
        if parent is None:
            off = np.array(p, float)
            W = np.eye(4)
        else:
            pi = [b[0] for b in BONES].index(parent)
            off = np.array(p, float) - np.array(BONES[pi][2], float)
            W = worlds[pi].copy()
        L = np.eye(4)
        L[:3, :3] = R[:3, :3]
        L[:3, 3] = off
        worlds.append(W @ L)
    return worlds


SEAT_LEGS = (90.0, -52.0, 0.0, 26.0)  # thigh, shin, foot, recline (deg): kit/seat_fit.py - lowest vertex and soles on the pan 0.254, crown 1.203 < roof 1.219


def seated_matrices(fig, legs=None):
    """the SEATED pose: kit/animate.py's sit rig (hips on a 0.45 m seat for a 1.80 m figure),
    scaled to this figure, and MIRRORED front-to-back: that rig's knees go to -z, but the exported
    figure faces +z (render-verified, scratch/swap/yawf_sheet.png).  S M S with S = diag(1,1,-1)
    is still a proper rotation.  The driver's hands are on the wheel; the passenger's in his lap."""
    import animate as A
    k = fig.h / 1.80
    hands = 1.0 if fig.name == "driver" else 0.0
    S = np.diag([1.0, 1.0, -1.0, 1.0])
    out = []
    key = A.sit_key(0.0, 0.0, hands)
    if legs is None:
        legs = SEAT_LEGS
    if legs is not None:                       # kit/seat_fit.py's solve for the car's own cabin
        th, sh, ft = legs[:3]
        if len(legs) > 3:                      # seat-back recline (hips x-rotation, deg)
            key["hips"] = (legs[3], 0.0, 0.0)
            # the head comes back level, so the gaze is forward through the windscreen, not up
            # at the roof: neck + head take the recline back between them
            key["neck"] = (-0.4 * legs[3], key["neck"][1], key["neck"][2])
            key["head"] = (-0.6 * legs[3], key["head"][1], key["head"][2])
        for side, sgn in (("L", 1.0), ("R", -1.0)):
            key["thigh." + side] = (sgn * th, 0.0, 0.0)
            key["shin." + side] = (sgn * sh, 0.0, 0.0)
            key["foot." + side] = (sgn * ft, 0.0, 0.0)
    for M in A.seated_world(key):
        M2 = S @ np.asarray(M, float) @ S
        M2[:3, 3] *= k
        out.append(M2)
    return out


def skin_blend(fig, worlds):
    """linear blend skinning on the figure's own two-bone weights (fig.W): the rigid nearest-bone
    rule below sheared the folded shin and shoe into one slab (scratch/swap/sit)."""
    V = fig.V
    out = np.zeros_like(V)
    for b in range(len(BONES)):
        w = fig.W[:, b]
        if not w.any():
            continue
        rest = np.eye(4)
        rest[:3, 3] = fig.bone_pos[b]
        Sk = worlds[b] @ np.linalg.inv(rest)
        out += w[:, None] * (V @ Sk[:3, :3].T + Sk[:3, 3])
    return out


def skin(fig, clip, t):
    """Rigid skinning: every vertex follows its single nearest bone.  A linear blend across a
    low-poly limb whose rings are only 10 verts wide pulls the shoe into long spikes, and the
    era's characters were rigid-segmented anyway.  The head stays pinned as it is in weights().
    Drive (seated) is the exception: it is skinned by skin_blend on seated_matrices."""
    if clip == "Drive":
        return skin_blend(fig, seated_matrices(fig))
    worlds = pose_bone_matrices(clip, t)
    V = fig.V.copy()
    out = np.zeros_like(V)
    best = np.argmax(fig.W, axis=1)
    for b, (nm, parent, p) in enumerate(BONES):
        sel = best == b
        if not sel.any():
            continue
        rest = np.eye(4)
        rest[:3, 3] = np.array(p, float)
        S = worlds[b] @ np.linalg.inv(rest)
        out[sel] = V[sel] @ S[:3, :3].T + S[:3, 3]
    return out


def export_static(fig, V, path, atlas_path):
    w = glb.Writer()
    tex = w.add_texture(open(atlas_path, "rb").read(), os.path.basename(atlas_path))
    prims = []
    tri = fig.F
    N = face_normals(V, tri)
    for mi, key in enumerate(("skin", "shirt", "trousers", "hair", "shoe")):
        sel = np.where(fig.FM == mi)[0]
        if not len(sel):
            continue
        cv = V[tri[sel].reshape(-1)]
        prims.append({
            "P": cv,
            "N": np.repeat(N[sel], 3, axis=0),
            "UV": fig.UV[tri[sel].reshape(-1)],
            "IDX": np.arange(len(cv)).reshape(-1, 3),
            "MAT": w.material(key, (1, 1, 1, 1), tex),
            "C": np.ones((len(cv), 4), np.float32),
        })
    mesh = w.mesh(fig.name + "_pose", prims)
    w.js["nodes"].insert(0, {"name": fig.name + "_pose", "mesh": mesh})
    w.js["scenes"][0]["nodes"] = [0]
    return w.save(path)


def export_poses(fig, name, atlas_path):
    n = 0
    for clip in ACTOR_POSES[name]:
        for k, t in enumerate(POSE_SPECS[clip]):
            V = skin(fig, clip, t)
            p = os.path.join(OUT, "%s_%s%d.glb" % (name, clip, k))
            export_static(fig, V, p, atlas_path)
            n += 1
    return n


if __name__ == "__main__":
    raise SystemExit(main())
