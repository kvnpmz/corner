"""hero.py - build the test hero (MakeHuman base mesh + CC0 targets) as media/hero.glb.

Hair, beard, brows and tee are the body's own vertices pushed out and painted, so every
edge blends into the skin with no seams. Eyes are spheres set in the eye helpers.

usage: python3 kit/hero.py [pose]   (poses in kit/poses.py; writes media/hero_<pose>.glb)
"""
import collections
import json
import warnings
import math
import os
import sys

import numpy as np
import trimesh

from rig import Rig
from poses import POSES

MH = "/workspace/tools/makehuman/makehuman/data"
HERE = os.path.dirname(os.path.abspath(__file__))
POSE = sys.argv[1] if len(sys.argv) > 1 else "lounge"
STYLE = sys.argv[2] if len(sys.argv) > 2 else "real"
TAG = (POSE if STYLE == "real" else f"{POSE}_{STYLE}") + os.environ.get("TAGX", "")
OUT = os.path.join(HERE, "..", "media", f"hero_{TAG}.glb")

TARGETS = {
    "macrodetails/universal-male-young-averagemuscle-averageweight": 0.6,
    "macrodetails/universal-male-young-maxmuscle-averageweight": 0.4,
    "macrodetails/caucasian-male-young": 1.0,
    "head/head-square": 0.45,
    "chin/chin-width-incr": 0.35,
    "chin/chin-prominent-incr": 0.3,
    "cheek/l-cheek-bones-incr": 0.35,
    "cheek/r-cheek-bones-incr": 0.35,
    "eyebrows/eyebrows-trans-down": 0.3,
    "neck/neck-scale-horiz-incr": 0.5,
    "mouth/mouth-lowerlip-middle-up": 0.7,
    "mouth/mouth-upperlip-middle-down": 0.5,
    "mouth/mouth-scale-horiz-decr": 0.2,
    "mouth/mouth-upperlip-volume-incr": 0.3,
    "neck/neck-scale-depth-incr": 0.3,
}

def load_obj(with_uv=False):
    v, vt, faces, ftex, groups = [], [], collections.defaultdict(list), collections.defaultdict(list), None
    for line in open(os.path.join(MH, "3dobjs/base.obj")):
        if line.startswith("v "):
            v.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("vt "):
            vt.append([float(x) for x in line.split()[1:3]])
        elif line.startswith("g "):
            groups = line.split()[1]
        elif line.startswith("f "):
            toks = [t.split("/") for t in line.split()[1:]]
            faces[groups].append([int(t[0]) - 1 for t in toks])
            ftex[groups].append([int(t[1]) - 1 if len(t) > 1 and t[1] else 0 for t in toks])
    if with_uv:
        return np.array(v), faces, np.array(vt), ftex
    return np.array(v), faces

TOON_TARGETS = {
    "eyes/l-eye-scale-incr": 0.6, "eyes/r-eye-scale-incr": 0.6,
    "eyes/l-eye-height2-incr": 0.3, "eyes/r-eye-height2-incr": 0.3,
    "nose/nose-scale-horiz-decr": 0.35, "nose/nose-point-width-decr": 0.4,
    "chin/chin-prominent-incr": 0.3, "chin/chin-width-incr": 0.2,
    "cheek/l-cheek-bones-incr": 0.35, "cheek/r-cheek-bones-incr": 0.35,
    "mouth/mouth-lowerlip-volume-incr": 0.4, "mouth/mouth-upperlip-volume-incr": 0.2,
    "neck/neck-scale-horiz-incr": 0.2,
}

REAL_TARGETS = {
    "macrodetails/universal-male-young-averagemuscle-averageweight": -0.35,
    "macrodetails/universal-male-young-maxmuscle-averageweight": 0.35,
    "torso/torso-muscle-pectoral-incr": 0.5, "torso/torso-muscle-dorsi-incr": 0.5,
    "armslegs/l-upperarm-muscle-incr": 0.6, "armslegs/r-upperarm-muscle-incr": 0.6,
    "armslegs/l-upperarm-shoulder-muscle-incr": 0.6, "armslegs/r-upperarm-shoulder-muscle-incr": 0.6,
    "armslegs/l-upperarm-scale-horiz-incr": 0.3, "armslegs/r-upperarm-scale-horiz-incr": 0.3,
    "armslegs/l-lowerarm-muscle-incr": 0.5, "armslegs/r-lowerarm-muscle-incr": 0.5,
    "forehead/forehead-nubian-incr": 0.45,
    "head/head-square": 0.3, "chin/chin-width-incr": 0.35,
    "nose/nose-trans-forward": 0.25, "nose/nose-point-width-incr": 0.2,

    "nose/nose-scale-depth-incr": 0.35, "nose/nose-hump-incr": 0.2,
    "chin/chin-bones-incr": 0.3, "chin/chin-prognathism-incr": 0.15,
    "cheek/r-cheek-bones-incr": 0.15, "cheek/l-cheek-bones-incr": 0.15,
}

def apply_targets(v):
    warnings.filterwarnings("ignore", "loadtxt")
    targets = dict(TARGETS)
    if STYLE == "toon":
        for k, w in TOON_TARGETS.items():
            targets[k] = targets.get(k, 0) + w
    if STYLE == "real":
        for k, w in REAL_TARGETS.items():
            targets[k] = targets.get(k, 0) + w
    for name, w in targets.items():
        d = np.loadtxt(os.path.join(MH, "targets", name + ".target"), comments="#", ndmin=2)
        if len(d):
            v[d[:, 0].astype(int)] += w * d[:, 1:4]
    return v

def tris(quads):
    out = []
    for f in quads:
        out += [[f[0], f[1], f[2]]] + ([[f[0], f[2], f[3]]] if len(f) == 4 else [])
    return np.array(out)

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def hexc(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])

SKIN = "/workspace/tools/makehuman-assets/x/skins/young_caucasian_male/young_lightskinned_male_diffuse.png"
TEX = 1024
HAIR = os.environ.get("HAIR", "short01")
OUTFIT = os.environ.get("OUTFIT", "flannel")

SKINMUL = np.array([float(x) for x in os.environ.get("SKINMUL", "0.92,0.84,0.76").split(",")])
TEECOL = os.environ.get("TEECOL", "#3a3a3f")
HAIRCOL = os.environ.get("HAIRCOL", "#3a2c20")
PRINTMUL = float(os.environ.get("PRINTMUL", "1.0"))
JEANSCOL = os.environ.get("JEANSCOL", "#3f5675")
JCLOSE = int(os.environ.get("JCLOSE", "31"))
JDIL = int(os.environ.get("JDIL", "7"))
GAMMA = 2.2

ASSETS = "/workspace/tools/makehuman-assets/x"

def fit_proxy(rel, v):
    """Fit a MakeHuman .mhclo proxy (hair, clothes) onto the reshaped base mesh v (rest pose).

    Each proxy vertex is a weighted sum of three body vertices plus an offset scaled by the
    body's own measured size, so the asset follows the targets the body was given.
    Returns positions, triangles, uvs and the texture path.
    """
    d = os.path.join(ASSETS, rel)
    name = os.path.basename(rel)
    refs, scale, obj = [], {}, None
    in_verts = False
    for line in open(os.path.join(d, name + ".mhclo")):
        t = line.split()
        if not t or t[0].startswith("#"):
            continue
        if t[0] in ("x_scale", "y_scale", "z_scale"):
            scale[t[0][0]] = (int(t[1]), int(t[2]), float(t[3]))
        elif t[0] == "obj_file":
            obj = t[1]
        elif t[0] == "verts":
            in_verts = True
        elif in_verts and len(t) == 9:
            refs.append([float(a) for a in t])
        elif in_verts and len(t) == 1 and t[0].isdigit():
            refs.append([float(t[0]), 0, 0, 1, 0, 0, 0, 0, 0])
        elif in_verts:
            in_verts = False
    r = np.array(refs)
    idx = r[:, :3].astype(int)
    s = np.array([abs(v[scale[a][0], i] - v[scale[a][1], i]) / scale[a][2] for i, a in enumerate("xyz")])
    pos = (v[idx] * r[:, 3:6, None]).sum(1) + r[:, 6:9] * s
    vt, fv, ft = [], [], []
    for line in open(os.path.join(d, obj)):
        if line.startswith("vt "):
            vt.append([float(a) for a in line.split()[1:3]])
        elif line.startswith("f "):
            toks = [q.split("/") for q in line.split()[1:]]
            fv.append([int(q[0]) - 1 for q in toks])
            ft.append([int(q[1]) - 1 for q in toks])
    tex = [l.split()[1] for l in open(os.path.join(d, name + ".mhmat")) if l.startswith("diffuseTexture")][0]
    return pos, tris(fv), tris(ft), np.array(vt), os.path.join(d, tex)

def raster(uv, tris_, vals, size=TEX):
    """Rasterize per-vertex values over UV triangles into a size x size float map (row 0 = v 1)."""
    out = np.zeros((size, size, vals.shape[1]), np.float32)
    px = np.c_[uv[:, 0] * size, (1 - uv[:, 1]) * size]
    for t in tris_:
        a, b, c = px[t]
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
        x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1 + 1, size), min(y1 + 1, size)
        if x1 <= x0 or y1 <= y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9:
            continue
        l1 = ((b[1] - c[1]) * (gx - c[0]) + (c[0] - b[0]) * (gy - c[1])) / d
        l2 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / d
        l3 = 1 - l1 - l2
        inside = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)
        if not inside.any():
            continue
        val = l1[..., None] * vals[t[0]] + l2[..., None] * vals[t[1]] + l3[..., None] * vals[t[2]]
        blk = out[y0:y1, x0:x1]
        blk[inside] = val[inside]
    return out

def main():
    v, faces, vt, ftex = load_obj(with_uv=True)
    v = apply_targets(v)
    if os.environ.get("FACEDUMP"):
        np.savez(os.environ["FACEDUMP"], v=v, f=tris(faces["body"]), eyes=np.array([v[np.unique(np.array(faces[k]))].mean(0) for k in ("helper-l-eye", "helper-r-eye")])); sys.exit()
    if os.environ.get("FACEV"):
        v = np.load(os.environ["FACEV"])["v"]
    rig = Rig(v)
    vp = rig.pose(v, POSES[POSE])
    head_rot = rig.rw["head"]

    leye_rest = v[np.unique(np.array(faces["helper-l-eye"]))]
    reye_rest = v[np.unique(np.array(faces["helper-r-eye"]))]
    leye = vp[np.unique(np.array(faces["helper-l-eye"]))]
    reye = vp[np.unique(np.array(faces["helper-r-eye"]))]

    F = tris(faces["body"])
    FT = tris(ftex["body"])
    keep = np.unique(F)
    remap = -np.ones(len(v), int)
    remap[keep] = np.arange(len(keep))
    m = trimesh.Trimesh(v[keep], remap[F], process=False)
    mp = trimesh.Trimesh(vp[keep], remap[F], process=False)
    p = m.vertices.copy()
    n = m.vertex_normals.copy()
    x, y, z = p[:, 0], p[:, 1], p[:, 2]

    eye_y = (leye_rest[:, 1].mean() + reye_rest[:, 1].mean()) / 2
    head = smoothstep(6.85, 7.05, y)
    ax = np.abs(x)

    hairline = eye_y - 0.1 + 0.7 * smoothstep(-0.2, 1.35, z)
    ear = (ax > 0.6) & (y < eye_y + 0.3) & (y > eye_y - 0.75) & (z > -0.35) & (z < 0.65)
    hair = smoothstep(hairline - 0.06, hairline + 0.1, y) * head * ~ear
    fade = np.zeros_like(y)
    if STYLE == "real":

        fl = eye_y - 0.35 - 0.5 * smoothstep(0.2, -0.4, z)
        fade = smoothstep(fl, fl + 0.55, y) * head * ~ear * smoothstep(1.15, 0.85, z)

        earzone = (smoothstep(0.50, 0.60, ax) * smoothstep(-0.45, -0.30, z) * smoothstep(0.62, 0.48, z)
                   * smoothstep(eye_y + 0.38, eye_y + 0.25, y))
        fade = fade * (1 - earzone) * np.where(z < -0.10, smoothstep(eye_y - 0.20, eye_y - 0.05, y), 1.0)
        hair = np.maximum(hair, fade)

        tline = eye_y + 0.12 + 0.45 * smoothstep(0.62, 0.4, ax)
        temple = smoothstep(tline, tline + 0.12, y) * smoothstep(0.42, 0.52, ax) * smoothstep(1.4, 1.18, z) * head * ~ear * (1 - earzone)
        pass

    hy = eye_y + 0.60

    hem_s = smoothstep(hy - 0.02, hy + 0.02, y)
    frontali = smoothstep(0.25, 0.58, z)
    central = smoothstep(0.56, 0.48, ax)
    g = frontali * central
    hair = hair * (hem_s * g + (1 - g))
    hair = hair * np.where(z < -0.10, smoothstep(eye_y - 0.45, eye_y - 0.35, y), 1.0)

    front_skin = smoothstep(hy + 0.45, hy + 0.20, y) * smoothstep(0.50, 0.72, z)
    hair = hair * (1 - front_skin)

    sb = (smoothstep(0.48, 0.56, ax) * smoothstep(0.52, 0.60, z) * smoothstep(0.80, 0.70, z)
          * smoothstep(eye_y - 0.85, eye_y - 0.72, y) * smoothstep(eye_y + 0.45, eye_y + 0.30, y) * head)
    pass
    if os.environ.get("DUMP"):
        hm = trimesh.Trimesh(p, m.faces, process=False)
        hm.visual.vertex_colors = np.c_[np.repeat((hair[:, None] * 255).astype(np.uint8), 3, 1), np.full(len(p), 255, np.uint8)]
        sel = np.all(y[m.faces] > 6.3, axis=1)
        hm.update_faces(sel); hm.remove_unreferenced_vertices()
        hm.export(os.environ["DUMP"]); print("eye_y", eye_y); sys.exit()
    if os.environ.get("SCALP"):

        sel = np.all(y[m.faces] > 6.3, axis=1)
        used = np.unique(m.faces[sel])
        rmr = -np.ones(len(p), int); rmr[used] = np.arange(len(used))

        shell = hair * (1 - smoothstep(0.45, 0.55, ax) * smoothstep(eye_y + 0.30, eye_y + 0.12, y))
        np.savez(os.environ["SCALP"], v=p[used], f=rmr[m.faces[sel]], h=shell[used])
        print("scalp", len(used), "verts"); sys.exit()
    rng = np.random.default_rng(7)
    clump = 0.5 + 0.5 * np.sin(x * 11 + z * 4 + rng.normal(0, 0.3, len(x))) * np.cos(z * 6 - y * 4)
    top = smoothstep(eye_y + 0.35, eye_y + 0.95, y)
    quiff = top * smoothstep(0.6, 1.3, z)
    lift = hair * 0.0

    lips = (np.abs(x) < 0.21) & (y > eye_y - 0.95) & (y < eye_y - 0.84) & (z > 1.15)
    upper = eye_y - (0.78 if STYLE == 'toon' else 0.95) + 0.4 * smoothstep(0.28, 0.62, ax) + 0.08 * smoothstep(0.24, 0.12, ax)
    beard = smoothstep(upper + 0.05, upper - 0.08, y) * smoothstep(0.15, 0.6, z)
    if STYLE == "real":

        zc = 0.33 + 0.22 * smoothstep(7.35, 7.7, y)
        btop = eye_y - 0.98 + 0.34 * smoothstep(0.25, 0.65, ax) + 0.7 * smoothstep(0.9, 0.55, z) * smoothstep(0.5, 0.65, ax)
        beard = smoothstep(btop + 0.04, btop - 0.06, y) * smoothstep(zc - 0.08, zc + 0.06, z)
        jl = eye_y - 1.1 + 0.15 * smoothstep(0.3, 0.68, ax) + 0.1 * smoothstep(0.5, 0.0, z)
        beard *= smoothstep(jl - 0.06, jl + 0.04, y) * smoothstep(-0.75, -0.45, n[:, 1])
    if os.environ.get("DBG"):
        print('ear z', z[ear].min(), z[ear].max(), 'ear y', y[ear].min(), y[ear].max(), 'ear outer pts z', np.percentile(z[ear & (ax > 0.75)], [5, 50, 95]) if (ear & (ax>0.75)).any() else None)
        b = beard > 0.4; print('eye_y', eye_y, 'beard y', y[b].min(), y[b].max(), 'face front z', z.max(), 'chin-ish y', y[(ax < 0.1) & (z > 0.9)].min() if ((ax<0.1)&(z>0.9)).any() else None)
        for zz in (1.2, 0.9, 0.6, 0.3, 0.0):
            sel = b & (np.abs(z - zz) < 0.1); print(' z', zz, 'beard ymin', y[sel].min() if sel.any() else None, 'ax', ax[sel].mean() if sel.any() else None)
    if STYLE == "real":
        beard *= ~lips
        beard = beard * 0.0
    else:
        beard *= smoothstep(7.1, 7.28, y) * smoothstep(-0.6, -0.3, n[:, 1]) * ~lips

    sb_b = (smoothstep(0.48, 0.56, ax) * smoothstep(0.52, 0.60, z) * smoothstep(0.80, 0.70, z)
            * smoothstep(eye_y - 1.05, eye_y - 0.90, y) * smoothstep(eye_y - 0.30, eye_y - 0.45, y) * head)
    beard = np.maximum(beard, sb_b)
    beard = beard * smoothstep(0.15, 0.35, z)
    beard = beard * 0.0

    bx = ax - 0.31
    brow_top = eye_y + 0.27 - 0.06 * smoothstep(0.0, 0.2, bx)
    brow = ((np.abs(bx) < 0.2) * smoothstep(brow_top - 0.085, brow_top - 0.05, y) * smoothstep(brow_top + 0.03, brow_top + 0.005, y) * (z > 1.0))

    neckline = 6.55 - 0.22 * smoothstep(0.4, 1.0, z)
    tee = smoothstep(neckline, neckline - 0.05, y) * (y > 0.9)
    tee *= ~((ax > 1.75) & (y < 4.55))

    wleg = np.zeros(len(v))
    for _b, _pairs in rig.weights.items():
        if _b.split(".")[0].startswith(("upperleg", "lowerleg", "pelvis")):
            wleg[_pairs[:, 0].astype(int)] += _pairs[:, 1]
    hem_y = rig.head["foot.L"][1]
    shorts = smoothstep(0.30, 0.62, wleg[keep]) * smoothstep(1.18, 1.06, y) * smoothstep(hem_y - 0.14, hem_y + 0.02, y)

    off = lift + 0.02 * beard + 0.006 * brow + 0.05 * tee + 0.06 * shorts
    posed = mp.vertices + mp.vertex_normals * off[:, None]
    if STYLE == "real":

        sm = trimesh.Trimesh(posed.copy(), mp.faces, process=False)
        trimesh.smoothing.filter_laplacian(sm, lamb=0.6, iterations=25, volume_constraint=False)
        tw = np.clip(tee * smoothstep(1.6, 1.2, ax), 0, 1)[:, None]
        posed = posed * (1 - tw) + (sm.vertices + mp.vertex_normals * 0.04) * tw

        rngf = np.random.default_rng(3)
        ph = rngf.uniform(0, 6.28, 4)
        belly = smoothstep(4.4, 5.0, y) * smoothstep(6.0, 5.4, y) * smoothstep(0.0, 0.6, z)
        wr = np.sin(y * 9.0 + 1.3 * np.sin(x * 3.1 + ph[0]) + ph[1]) * (0.6 + 0.4 * np.sin(x * 5.3 + ph[2]))
        sleeve = smoothstep(1.55, 1.75, ax) * smoothstep(6.2, 5.6, y)
        sr = np.sin(ax * 14.0 + 2 * np.sin(z * 4 + ph[3]))
        fdisp = (0.16 * wr * (0.35 + 0.65 * belly) + 0.05 * belly + 0.035 * sr * sleeve) * tee
        pzone = smoothstep(1.45, 1.1, ax) * smoothstep(4.5, 4.8, y) * smoothstep(6.15, 5.9, y) * smoothstep(0.2, 0.5, z)
        fdisp = fdisp * (1 - 0.85 * pzone)
        posed = posed + mp.vertex_normals * fdisp[:, None]

    pairs = np.unique(np.c_[remap[F].ravel(), FT.ravel()], axis=0)
    index = {(a, b): i for i, (a, b) in enumerate(map(tuple, pairs))}
    SF = np.array([[index[(remap[F][i, k], FT[i, k])] for k in range(3)] for i in range(len(F))])
    pv, pt = pairs[:, 0], pairs[:, 1]
    uv = vt[pt]

    ex = np.abs(ax - 0.3)
    liner = (ex < 0.14) * smoothstep(eye_y + 0.0, eye_y + 0.04, y) * smoothstep(eye_y + 0.12, eye_y + 0.07, y) * (z > 1.05)
    cheek = smoothstep(0.22, 0.0, np.hypot(ax - 0.42, y - (eye_y - 0.42))) * (z > 0.9)

    bake = np.ones_like(y)
    if STYLE == "real":
        pn_ = trimesh.Trimesh(posed, mp.faces, process=False).vertex_normals
        tl = math.radians(-38.0)
        Rt = np.array([[1, 0, 0], [0, math.cos(tl), -math.sin(tl)], [0, math.sin(tl), math.cos(tl)]])
        wn = pn_ @ Rt.T
        Ld = np.array([-4.0, 5.0, 3.0]); Ld /= np.linalg.norm(Ld)
        lam = np.clip(wn @ Ld, 0, 1)
        sm_ = trimesh.Trimesh(posed.copy(), mp.faces, process=False)
        trimesh.smoothing.filter_laplacian(sm_, lamb=0.5, iterations=4)
        cav = np.clip(((sm_.vertices - posed) * pn_).sum(1) * 25, -1, 1)
        sky = 0.5 + 0.5 * wn[:, 1]
        light = 0.62 * lam + 0.28 * sky - 0.25 * np.clip(cav, 0, 1) + 0.08
        t3 = np.clip(light, 0, 1) * 3; fr = t3 - np.floor(t3)
        bake = np.clip((np.floor(t3) + smoothstep(0.3, 0.7, fr)) / 3, 0, 1)

    pr_u, pr_v = (x + 1.25) / 2.5, (5.95 - y) / 1.25
    pr_f = (z > 0.4).astype(float) * tee

    lipy = eye_y - 0.90
    seam = smoothstep(0.065, 0.0, np.abs(y - lipy)) * smoothstep(0.27, 0.14, ax) * smoothstep(1.0, 1.22, z)
    lipv = smoothstep(0.12, 0.0, np.abs(y - (lipy - 0.11))) * smoothstep(0.26, 0.15, ax) * smoothstep(1.0, 1.30, z)

    theta = np.arctan2(n[:, 2], np.where(x > 0, 1.0, -1.0) * n[:, 0])
    seamzone = smoothstep(0.95, 0.25, y)
    jseam = smoothstep(0.26, 0.09, np.abs(theta - 0.95)) * shorts * seamzone
    jgrain = (0.5 + 0.5 * np.sin(theta * 14)) * shorts
    masks = np.c_[hair, beard, brow, tee, shorts, clump, liner, cheek, pr_u, pr_v, pr_f, bake, seam, lipv, jseam, jgrain][pv]
    M = raster(uv, SF, masks)
    from PIL import Image, ImageFilter
    from scipy.ndimage import gaussian_filter, grey_closing, grey_dilation
    M = gaussian_filter(M, sigma=(1.2, 1.2, 0))
    if os.environ.get("MASKDUMP"):
        Image.fromarray((np.clip(M[..., 4], 0, 1) * 255).astype(np.uint8)).save(os.environ["MASKDUMP"])
        print("maskdump ->", os.environ["MASKDUMP"])
    hairM, beardM, browM, teeM, shortsM, clumpM, linerM, cheekM, prU, prV, prF, bakeM, seamM, lipvM, seamJM, grainJM = [M[..., i:i + 1] for i in range(16)]

    sm = shortsM[..., 0]
    m = sm > 0.4
    jr0, jr1 = int((1 - 0.52) * TEX), int((1 - 0.28) * TEX)
    for r in range(jr0, jr1):
        c = np.where(m[r])[0]
        if len(c) > 1:
            sm[r, c.min():c.max() + 1] = np.maximum(sm[r, c.min():c.max() + 1], 1.0)
    shortsM = np.clip(grey_closing(sm[..., None], size=(JCLOSE, JCLOSE, 1)), 0, 1)

    shortsM = np.clip(grey_dilation(shortsM, size=(JDIL, JDIL, 1)), 0, 1)
    if STYLE == "toon":
        teeM = smoothstep(0.2, 0.8, teeM)

    skin = np.asarray(Image.open(SKIN).convert("RGB").resize((TEX, TEX), Image.LANCZOS), np.float32) / 255
    skin = skin * SKINMUL
    sat = float(os.environ.get("SKINSAT", "1.0"))
    if sat != 1.0:
        _l = skin.mean(-1, keepdims=True)
        skin = np.clip(_l + (skin - _l) * sat, 0, 1)
    skin = np.clip((skin - 0.5) * 1.1 + 0.5, 0, 1)
    if STYLE == "toon":

        from scipy.ndimage import gaussian_filter as gf, median_filter
        soft = gf(median_filter(skin, size=(7, 7, 1)), sigma=(5, 5, 0))
        skin = 0.9 * soft + 0.1 * skin
        lum = skin.mean(-1, keepdims=True)
        skin = np.clip(lum + (skin - lum) * 0.95, 0, 1) * np.array([1.0, 0.95, 0.9])
    tr = np.random.default_rng(11)
    grain = tr.random((TEX, TEX, 1)).astype(np.float32)
    dots = (grain > 0.35).astype(np.float32)
    col = skin
    beard_a = beardM * ((0.55 if STYLE == 'toon' else 0.70) + 0.30 * dots) * np.clip(beardM * 1.6, 0, 1)
    if STYLE == "real":
        beard_a = beard_a * smoothstep(0.10, 0.42, beardM + (dots - 0.5) * 0.12)
    col = col * (1 - 0.80 * beard_a) + hexc("#2e2014") * 0.80 * beard_a
    col = col * (1 - 0.52 * browM) + hexc("#4a3520") * 0.52 * browM
    if STYLE == "real":
        col = col * (1 - 0.55 * seamM) + hexc("#6b3a2e") * 0.55 * seamM
        col = np.clip(col + lipvM * (1 - seamM) * np.array([0.055, 0.014, 0.0]), 0, 1)
    if STYLE == "toon":
        col = col * (1 - 0.55 * linerM) + hexc("#2a1a12") * 0.55 * linerM
        col = col * (1 - 0.18 * cheekM) + hexc("#d9776a") * 0.18 * cheekM

    rs2 = np.random.default_rng(9)
    softn = gaussian_filter(rs2.random((TEX, TEX)), 5)
    softn = (softn - softn.mean()) / (softn.std() + 1e-6)
    blotn = gaussian_filter(rs2.random((TEX, TEX)), 26)
    blotn = (blotn - blotn.mean()) / (blotn.std() + 1e-6)
    strandm = (0.93 + 0.085 * softn + 0.055 * blotn)[..., None]
    hair_c = hexc(HAIRCOL) * strandm * (0.94 + 0.10 * clumpM)
    if STYLE == "real":
        hairM = hairM * np.where(hairM > 0.85, 1.0, 0.45 + 0.55 * dots)
    col = col * (1 - hairM) + hair_c * hairM

    denim = hexc(JEANSCOL) * (0.972 + 0.06 * grainJM) * (0.99 + 0.02 * grain)
    col = col * (1 - shortsM) + denim * shortsM
    stitch = np.clip(seamJM, 0, 1) * shortsM
    col = col * (1 - 0.60 * stitch) + (np.clip(hexc(JEANSCOL) * 1.60 + 0.02, 0, 1)) * (0.60 * stitch)
    tee_c = hexc(TEECOL) * (0.9 + 0.2 * grain)
    if STYLE == "toon":

        cu, cv = np.meshgrid(np.arange(TEX), np.arange(TEX))
        band_u = ((cu // 30) % 2)[..., None]
        band_v = ((cv // 30) % 2)[..., None]
        red, cream, dark = hexc("#a3262a"), hexc("#c9634f"), hexc("#6e1a1c")
        tee_c = np.where(band_u & band_v, cream, np.where(band_u | band_v, red, dark)) * (0.92 + 0.1 * grain)
        if OUTFIT == "polo":
            tee_c = hexc("#2f6f73") * (0.92 + 0.12 * grain)
    col = col * (1 - teeM) + tee_c * teeM
    if STYLE == "real":

        rng2 = np.random.default_rng(21)
        blot = gaussian_filter(rng2.normal(size=(TEX, TEX)), 10); blot /= blot.std()
        col = col * (1 + 0.05 * blot[..., None])
        fu, fv = np.meshgrid(np.linspace(0, 1, TEX), np.linspace(0, 1, TEX))
        warp = gaussian_filter(rng2.normal(size=(TEX, TEX)), 30); warp /= warp.std()
        fold = np.sin((fu * 0.6 + fv) * 70 + 2.5 * warp) * np.clip(gaussian_filter(rng2.normal(size=(TEX, TEX)), 25) * 30, 0, 1)
        col = col + teeM * (0.12 * fold[..., None])

        pim = np.asarray(Image.open(os.path.join(HERE, "..", "media", "tee_print.png")).convert("RGBA"), np.float32) / 255
        ph_, pw_ = pim.shape[:2]
        ok = (prU > 0) & (prU < 1) & (prV > 0) & (prV < 1) & (prF > 0.5)
        iu = np.clip((prU * pw_).astype(int), 0, pw_ - 1)[..., 0]; iv = np.clip((prV * ph_).astype(int), 0, ph_ - 1)[..., 0]
        pa = pim[iv, iu, 3:4] * ok
        col = col * (1 - pa) + np.clip(pim[iv, iu, :3] * 1.25 * PRINTMUL, 0, 1) * (0.95 + 0.1 * fold[..., None]) * pa
    tex = Image.fromarray((np.clip(col, 0, 1) ** GAMMA * 255).astype(np.uint8))
    if STYLE == "real":
        b_ = 0.3 + 0.55 * bakeM
        lit = np.array([1.42, 1.38, 1.31]); shade = np.array([0.95, 0.9, 0.85])
        lum_ = col.mean(2, keepdims=True); col = lum_ + 0.62 * (col - lum_)
        col = np.clip(col * (shade + (lit - shade) * b_), 0, 1)
        col = np.clip(col + teeM * (0.05 + 0.2 * b_ ** 1.5) * np.array([0.95, 0.97, 1.0]), 0, 1)
        tex = Image.fromarray((np.clip(col, 0, 1) ** GAMMA * 255).astype(np.uint8))
    if STYLE == "real":

        crush = int(os.environ.get("TEXCRUSH", "1"))
        if crush > 1:
            tex = tex.resize((TEX // crush, TEX // crush), Image.BOX).resize((TEX, TEX), Image.NEAREST)
    tex.save(os.path.join(HERE, "..", "media", f"hero_{TAG}_tex.png"))

    dull = np.clip((0.4 if STYLE == "toon" else 0.35) * teeM + 0.8 * hairM + 0.6 * beardM + browM, 0, 1)[..., 0]
    mr = np.zeros((TEX, TEX, 3), np.uint8)
    mr[..., 1] = (((0.82 if STYLE == "toon" else 0.6) + 0.18 * dull) * 255).astype(np.uint8)
    mr[..., 2] = (dull * 255).astype(np.uint8)
    mat = trimesh.visual.material.PBRMaterial(baseColorTexture=tex, metallicRoughnessTexture=Image.fromarray(mr),
                                              metallicFactor=1.0, roughnessFactor=1.0)
    pn = trimesh.Trimesh(posed, mp.faces, process=False).vertex_normals
    body_mesh = trimesh.Trimesh(posed[pv] * 0.1, SF, vertex_normals=pn[pv], process=False)
    body_mesh.visual = trimesh.visual.TextureVisuals(uv=uv, material=mat)
    parts = [body_mesh]
    mp_normals = mp.vertex_normals

    if os.environ.get("HAIRMESH"):
        hd = np.load(os.environ["HAIRMESH"])
        R, h0, h1 = rig.rw["head"], rig.head["head"], rig.hp["head"]
        hv = (hd["v"] - h0) @ R.T + h1
        lin = hexc(HAIRCOL) ** GAMMA
        hm = trimesh.Trimesh(hv * 0.1, hd["f"], process=False)

        c0 = hd["v"].mean(0)
        hv_ = hd["v"]
        rs = np.random.default_rng(5)
        ph_ = rs.uniform(0, 6.283, 4)

        s1 = 0.5 + 0.5 * np.sin(hv_[:, 0] * 26 + 1.6 * np.sin(hv_[:, 2] * 5 + ph_[0]) + 0.8 * np.sin(hv_[:, 1] * 7 + ph_[1]))
        s2 = 0.5 + 0.5 * np.sin(hv_[:, 2] * 12 + ph_[2] + 0.9 * np.sin(hv_[:, 0] * 4))
        s3 = 0.5 + 0.5 * np.sin((hv_[:, 2] - 0.6 * hv_[:, 1]) * 21 + 1.3 * np.sin(hv_[:, 0] * 9 + ph_[3]))
        strand = 0.35 * s1 + 0.25 * s2 + 0.40 * s3
        streak = 0.91 + 0.12 * strand
        tl = math.radians(-38.0)
        Rt = np.array([[1, 0, 0], [0, math.cos(tl), -math.sin(tl)], [0, math.sin(tl), math.cos(tl)]])
        wn = hm.vertex_normals @ Rt.T
        Ld = np.array([-4.0, 5.0, 3.0]); Ld /= np.linalg.norm(Ld)
        light = 0.62 * np.clip(wn @ Ld, 0, 1) + 0.28 * (0.5 + 0.5 * wn[:, 1]) + 0.08
        t3 = np.clip(light, 0, 1) * 3; fr = t3 - np.floor(t3)
        hb = np.clip((np.floor(t3) + smoothstep(0.3, 0.7, fr)) / 3, 0, 1)[:, None]
        lit = np.array([1.4, 1.34, 1.26]); shade = np.array([0.8, 0.7, 0.7])
        hc = hexc(HAIRCOL)[None] * streak[:, None] * (shade + (lit - shade) * hb)
        hm.visual = trimesh.visual.ColorVisuals(hm, vertex_colors=np.c_[np.clip(hc, 0, 1) ** GAMMA * 255, np.full(len(hv), 255)].astype(np.uint8))
        parts.append(hm)
    else:
      hp_, hf, hft, hvt, htex = fit_proxy(f"hair/{HAIR}", v)
      R, h0, h1 = rig.rw["head"], rig.head["head"], rig.hp["head"]
      hp_ = (hp_ - h0) @ R.T + h1
      pairs_h = np.unique(np.c_[hf.ravel(), hft.ravel()], axis=0)
      ih = {(a, b): i for i, (a, b) in enumerate(map(tuple, pairs_h))}
      HF = np.array([[ih[(hf[i, k], hft[i, k])] for k in range(3)] for i in range(len(hf))])
      himg = np.asarray(Image.open(htex).convert("RGBA"), np.float32) / 255
      himg[..., :3] = np.clip(himg[..., :3] * np.array([0.8, 0.68, 0.6]), 0, 1) ** GAMMA
      himg = Image.fromarray((himg * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS)
      hmat = trimesh.visual.material.PBRMaterial(baseColorTexture=himg, metallicFactor=0.3, roughnessFactor=0.85,
                                                 alphaMode="MASK", alphaCutoff=0.45, doubleSided=True)
      hair_mesh = trimesh.Trimesh(hp_[pairs_h[:, 0]] * 0.1, HF, process=False)
      hair_mesh.visual = trimesh.visual.TextureVisuals(uv=hvt[pairs_h[:, 1]], material=hmat)
      parts.append(hair_mesh)

    for e in (leye, reye):
        c = e.mean(0)
        r = (e.max(0) - e.min(0)).max() / 2 * 0.92
        s = trimesh.creation.icosphere(subdivisions=4 if STYLE == "real" else 3, radius=r)
        d = (s.vertices @ head_rot)[:, 2] / r
        ec = np.tile(hexc("#d8d0c1") if STYLE == "real" else hexc("#e9e2d6"), (len(s.vertices), 1))
        if STYLE == "toon":
            ec[:] = hexc("#f4f1ec")
            ec[d > 0.74] = hexc("#6b4428")
            ec[d > 0.9] = hexc("#0c0805")
            hv = (s.vertices @ head_rot) / r
            ec[(hv[:, 2] > 0.7) & (np.hypot(hv[:, 0] + 0.28, hv[:, 1] - 0.3) < 0.14)] = hexc("#ffffff")
        else:

            ec[d > 0.92] = hexc("#5c3d22")
            ec[d > 0.975] = hexc("#0c0805")

            hv = (s.vertices @ head_rot) / r
            hl = (np.hypot(hv[:, 0] + 0.26, hv[:, 1] - 0.36) < 0.13) & (hv[:, 2] > 0.62)
            ec[hl] = hexc("#fffaf2")
        s.vertices += c
        s.vertices *= 0.1
        ec = ec ** 2.2
        s.visual = trimesh.visual.ColorVisuals(s, vertex_colors=(np.c_[ec, np.ones(len(ec))] * 255).astype(np.uint8))
        parts.append(s)

    scene = trimesh.Scene()
    for i, part in enumerate(parts):
        scene.add_geometry(part, node_name=f"hero_{i}")
    scene.export(OUT, include_normals=True)
    if STYLE == "real" and os.environ.get("UNLIT", "1") == "1":
        os.system(f"python3 {os.path.join(HERE, 'unlit.py')} {OUT} 0" + (" g1" if os.environ.get("HAIRMESH") else ""))
    pts = {
        "wrist_R": rig.hp["wrist.R"], "wrist_L": rig.hp["wrist.L"],
        "palm_R": np.mean([rig.hp[f"finger{i}-1.R"] for i in range(2, 6)], 0),
        "head": rig.hp["head"], "tip_R": rig.bone_tip("finger3-3.R"), "eyes": (leye.mean(0) + reye.mean(0)) / 2,
    }
    body = parts[0].vertices
    ci = np.argmax(np.where((np.abs(x) < 0.05) & (np.abs(y - 5.15) < 0.08), z, -9))
    pts["chest"] = posed[ci]
    pts["chest_n"] = mp_normals[ci]
    json.dump({"points": {k: (np.asarray(q) * 0.1).round(4).tolist() for k, q in pts.items()},
               "verts": body[::7].round(4).tolist()}, open(OUT.replace(".glb", ".json"), "w"))
    lo, hi = parts[0].bounds
    print("hero.glb", len(parts[0].vertices), "verts; bounds", lo.round(3), hi.round(3), "eye y", round(eye_y * 0.1, 3))

if __name__ == "__main__":
    main()
