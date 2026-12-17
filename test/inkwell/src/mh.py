"""MakeHuman CC0 helpers: base mesh, targets, proxy fitting and linear-blend posing.

Units are MakeHuman decimetres with y up and the character facing +z. The export step
converts to Blender metres (z up, facing -y).
"""
import collections
import json
from pathlib import Path

import numpy as np

MH = Path("/workspace/tools/makehuman/makehuman/data")
ASSETS = Path(__file__).resolve().parents[1] / "assets" / "mh"


def load_obj(path):
    v, vt, fv, ft, group = [], [], collections.defaultdict(list), collections.defaultdict(list), "all"
    for line in open(path):
        if line.startswith("v "):
            v.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("vt "):
            vt.append([float(x) for x in line.split()[1:3]])
        elif line.startswith("g "):
            group = line.split()[1]
        elif line.startswith("f "):
            toks = [t.split("/") for t in line.split()[1:]]
            fv[group].append([int(t[0]) - 1 for t in toks])
            ft[group].append([int(t[1]) - 1 if len(t) > 1 and t[1] else 0 for t in toks])
    return np.array(v, float), np.array(vt, float), fv, ft


def load_base():
    v, vt, fv, ft = load_obj(MH / "3dobjs/base.obj")
    return v, vt, np.array(fv["body"]), np.array(ft["body"])


def target(name):
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        d = np.loadtxt(MH / "targets" / (name + ".target"), comments="#", ndmin=2)
    if d.size == 0:
        return np.zeros(0, int), np.zeros((0, 3))
    return d[:, 0].astype(int), d[:, 1:4]


def apply_targets(v, targets):
    v = v.copy()
    for name, w in targets.items():
        idx, d = target(name)
        v[idx] += w * d
    return v


def morph(n, names):
    out = np.zeros((n, 3))
    for name, w in names.items():
        idx, d = target(name)
        out[idx] += w * d
    return out


class Proxy:
    """A .mhclo or .proxy file: each vertex is three weighted base vertices plus a scaled offset."""

    def __init__(self, path):
        path = Path(path)
        self.dir = path.parent
        self.refs, self.scale, self.obj, self.delete, self.material = [], {}, None, set(), None
        mode = None
        for line in open(path, encoding="utf-8", errors="ignore"):
            t = line.split()
            if not t or t[0].startswith("#"):
                continue
            if t[0] in ("x_scale", "y_scale", "z_scale"):
                self.scale[t[0][0]] = (int(t[1]), int(t[2]), float(t[3]))
            elif t[0] == "obj_file":
                self.obj = t[1]
            elif t[0] == "material":
                self.material = t[1]
            elif t[0] == "verts":
                mode = "verts"
            elif t[0] == "delete_verts":
                mode = "delete"
            elif mode == "verts" and len(t) == 9:
                self.refs.append([float(a) for a in t])
            elif mode == "verts" and len(t) == 1 and t[0].isdigit():
                self.refs.append([float(t[0]), 0, 0, 1, 0, 0, 0, 0, 0])
            elif mode == "delete":
                i = 0
                while i < len(t):
                    if i + 2 < len(t) and t[i + 1] == "-":
                        self.delete.update(range(int(t[i]), int(t[i + 2]) + 1))
                        i += 3
                    elif t[i].isdigit():
                        self.delete.add(int(t[i]))
                        i += 1
                    else:
                        mode = None
                        break
            else:
                mode = None if mode == "verts" else mode
        r = np.array(self.refs)
        self.idx = r[:, :3].astype(int)
        self.w = r[:, 3:6]
        self.off = r[:, 6:9]
        v, vt, fv, ft = load_obj(self.dir / self.obj)
        self.vt = vt
        self.fv = [f for g in fv.values() for f in g]
        self.ft = [f for g in ft.values() for f in g]

    def scales(self, v):
        return np.array([abs(v[self.scale[a][0], i] - v[self.scale[a][1], i]) / self.scale[a][2]
                         for i, a in enumerate("xyz")])

    def fit(self, v, rot=None, rest=None):
        """Fit on base positions v. With rot (per base vertex 3x3) the offsets turn with the pose."""
        s = self.scales(v if rest is None else rest)
        base = (v[self.idx] * self.w[:, :, None]).sum(1)
        off = self.off * s
        if rot is not None:
            r = (rot[self.idx] * self.w[:, :, None, None]).sum(1)
            off = np.einsum("nij,nj->ni", r, off)
        return base + off

    def texture(self, kind="diffuseTexture"):
        if self.material is None:
            mats = list(self.dir.glob("*.mhmat"))
            if not mats:
                return None
            mat = mats[0]
        else:
            mat = self.dir / self.material
        for line in open(mat):
            if line.startswith(kind):
                return self.dir / line.split()[1]
        return None


def rot(deg):
    ax, ay, az = np.radians(deg)
    cx, sx, cy, sy, cz, sz = np.cos(ax), np.sin(ax), np.cos(ay), np.sin(ay), np.cos(az), np.sin(az)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rz @ ry @ rx


class Rig:
    """MakeHuman default skeleton and weights. Angles are Euler degrees about world axes
    of the rest pose, inherited down the chain (same convention as the series' rig.py)."""

    def __init__(self, v):
        rigs = MH / "rigs"
        skel = json.load(open(rigs / "default.mhskel"))
        joints = {k: v[idx].mean(0) for k, idx in skel["joints"].items()}
        self.bones = skel["bones"]
        self.head = {b: joints[d["head"]] for b, d in self.bones.items()}
        self.tail = {b: joints[d["tail"]] for b, d in self.bones.items()}
        order, seen = [], set()

        def visit(b):
            if b in seen:
                return
            p = self.bones[b]["parent"]
            if p:
                visit(p)
            seen.add(b)
            order.append(b)

        for b in self.bones:
            visit(b)
        self.order = order
        w = json.load(open(rigs / "default_weights.mhw"))["weights"]
        self.weights = {b: np.array(pairs) for b, pairs in w.items() if len(pairs)}
        self.n = len(v)

    def solve(self, angles):
        rw, hp = {}, {}
        for b in self.order:
            p = self.bones[b]["parent"]
            local = rot(angles.get(b, (0, 0, 0)))
            if p:
                rw[b] = rw[p] @ local
                hp[b] = hp[p] + rw[p] @ (self.head[b] - self.head[p])
            else:
                rw[b] = local
                hp[b] = self.head[b]
        return rw, hp

    def pose(self, v, angles):
        rw, hp = self.solve(angles)
        out = np.zeros_like(v)
        rmat = np.zeros((len(v), 3, 3))
        total = np.zeros(len(v))
        for b, pairs in self.weights.items():
            idx = pairs[:, 0].astype(int)
            wt = pairs[:, 1]
            out[idx] += wt[:, None] * ((v[idx] - self.head[b]) @ rw[b].T + hp[b])
            rmat[idx] += wt[:, None, None] * rw[b]
            total[idx] += wt
        moved = total > 1e-6
        out[moved] /= total[moved][:, None]
        out[~moved] = v[~moved]
        rmat[moved] /= total[moved][:, None, None]
        rmat[~moved] = np.eye(3)
        self.rw, self.hp = rw, hp
        return out, rmat

    def joint(self, b, rw=None, hp=None):
        rw = rw or self.rw
        hp = hp or self.hp
        return hp[b], hp[b] + rw[b] @ (self.tail[b] - self.head[b])


def vertex_uv(fv, ft, vt, n):
    """One UV per vertex (the first seen). Good away from seams."""
    uv = np.full((n, 2), np.nan)
    for f, t in zip(fv, ft):
        for a, b in zip(f, t):
            if np.isnan(uv[a, 0]):
                uv[a] = vt[b]
    return uv


def to_blender(p):
    """MakeHuman dm (x right-of-character-left, y up, z forward) to Blender metres, facing -y."""
    p = np.asarray(p) * 0.1
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)
