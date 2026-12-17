"""The afterrain-art man: the same rig, poses and performance as character.py, rebuilt to
the production budget of about 7,500 triangles and dressed in the afterrain (Stella) artwork.

Changes from character.py:
  - head shape pulled toward the afterrain portrait (larger, wider-set eyes, slimmer jaw,
    lower forehead), so the painted face lands on matching forms
  - a fuller, lumpy hair shell with the portrait's lower hairline and long sideburns
  - male_casualsuit03 (open-collar shirt + jeans), painted as the rust shirt-jacket
  - a navy turtleneck: a tube bound to the neck that also fills the shirt's V opening
  - display meshes are decimated copies of the detailed ones (ar_decimate.py, in Blender),
    bound to them by barycentric coordinates. The UV layouts match, so the lighting baked on
    the detailed meshes still drops straight onto the display meshes.

usage: python ar_character.py rest    -> build/ar/char/rest.npz  (detailed parts, rest pose, + weights)
                                         build/ar/char/fields.npz (painting fields)
       src/bl src/ar_decimate.py      -> build/ar/char/lo_rest.npz
       python ar_character.py bind    -> build/ar/char/bind.npz  (display -> detailed bindings)
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import character as C
import mh
import noise as N

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "build" / "ar"
CHAR = AR / "char"

AR_SHAPE = {
    **C.SHAPE,
    "chin/chin-width-incr": 0.0,
    "chin/chin-width-decr": 0.3,
    "head/head-fat-decr": 0.6,
    "cheek/l-cheek-volume-decr": 0.5,
    "cheek/r-cheek-volume-decr": 0.5,
    "eyes/l-eye-scale-incr": 0.7,
    "eyes/r-eye-scale-incr": 0.7,
    "eyes/l-eye-trans-out": 0.25,
    "eyes/r-eye-trans-out": 0.25,
    "nose/nose-trans-up": 0.3,
    "nose/nose-scale-horiz-incr": 0.0,
    "nose/nose-scale-horiz-decr": 0.1,
    "mouth/mouth-trans-up": 0.25,
    "forehead/forehead-scale-vert-decr": 0.4,
}
CLOTH = mh.ASSETS / "clothes/male_casualsuit03/male_casualsuit03.mhclo"

# Turtleneck tube (MakeHuman dm, y up, z forward). theta = 0 is the front of the neck.
KNIT_SEG = 24          # around the neck
KNIT_T = (0.0, 0.18, 0.42, 0.62, 0.80, 0.93, 1.0)   # rows from hem to roll top


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class ARCharacter(C.Character):
    def __init__(self):
        saved = C.SHAPE, C.CLOTH
        C.SHAPE, C.CLOTH = AR_SHAPE, CLOTH
        try:
            super().__init__()
        finally:
            C.SHAPE, C.CLOTH = saved
        self.full_fv = self.fv
        self._knit_build()
        self.binds = None
        if (CHAR / "bind.npz").exists():
            self.binds = dict(np.load(CHAR / "bind.npz"))
            self.lo_rest = dict(np.load(CHAR / "lo_rest.npz"))

    # ---------------------------------------------------------------- hair
    def _hair_fields(self):
        p = self.rest
        ey = (self.eye_l[1] + self.eye_r[1]) / 2
        ez = (self.eye_l[2] + self.eye_r[2]) / 2
        self.ey, self.ez = ey, ez
        cz = ez - 0.75
        th = np.arctan2(p[:, 0], p[:, 2] - cz)
        a = np.abs(th)
        # The portrait's hairline: low and nearly straight across the forehead, a soft
        # corner at the temples, then long sideburns in front of the ears.
        front = ey + 0.56
        side = ey + 0.27
        back = ey - 0.80
        line = np.where(a < 1.15, front + (side - front) * np.clip((a - 0.36) / 0.79, 0, 1) ** 1.4,
                        side + (back - side) * np.clip((a - 1.15) / 1.30, 0, 1) ** 0.8)
        burn = np.exp(-((a - 1.25) / 0.10) ** 2)
        line = line - 0.58 * burn
        ear = np.exp(-((a - 1.62) / 0.22) ** 2) * np.exp(-((p[:, 1] - (ey - 0.10)) / 0.40) ** 2)
        line = line + 0.50 * ear
        h = p[:, 1] - line
        self.hair_h = h
        self.hair_w = np.clip(h / 0.06 + 0.5, 0, 1) * (p[:, 1] > ey - 1.2) * (np.abs(p[:, 0]) < 1.3)
        top = np.clip((p[:, 1] - (ey + 0.1)) / 0.9, 0, 1)
        # A full mass: about 1.5 cm over the temples rising to 5 cm on the crown, a lift at
        # the front, and lumpy clumps stretched along the flow (front to back) so the
        # decimated display mesh breaks into chunky locks.
        thick = 0.15 + 0.28 * top ** 1.1
        thick += 0.07 * np.exp(-((th + 0.25) / 0.55) ** 2) * top ** 0.7
        thick += 0.12 * np.exp(-((a - 1.45) / 0.45) ** 2) * smooth(ey - 0.2, ey + 0.35, p[:, 1])
        thick *= 1 - 0.35 * np.clip((a - 1.9) / 0.6, 0, 1) * (1 - top)
        q = np.stack([p[:, 0] * 5.0, p[:, 1] * 4.0, p[:, 2] * 2.0], -1)
        lumps = N.fbm3(q, 3, seed=41)
        thick *= 0.50 + 1.0 * lumps
        rise = np.clip(h / 0.14, 0, 1)
        self.hair_t = thick * rise ** 0.7 * (p[:, 1] > ey - 1.2)
        mouth_y = 7.385
        self.mouth_y = mouth_y
        ax = np.abs(p[:, 0])
        cheek = 7.52 + 0.26 * np.clip((ax - 0.30) / 0.55, 0, 1) + 0.14 * np.clip((ax - 0.78) / 0.18, 0, 1)
        up = np.clip((cheek - p[:, 1]) / 0.12, 0, 1)
        neck = np.clip((p[:, 1] - 6.55) / 0.25, 0, 1)
        fwd = np.clip((p[:, 2] - 0.25) / 0.25, 0, 1)
        lip = (np.clip(1 - ax / 0.27, 0, 1) ** 0.6 * np.clip(1 - np.abs(p[:, 1] - mouth_y) / 0.085, 0, 1)
               * (p[:, 2] > 1.30))
        self.lip_w = np.clip(lip * 1.6, 0, 1)
        self.beard_w = up * neck * fwd * (1 - self.lip_w) * (1 - self.hair_w)

    # ---------------------------------------------------------------- turtleneck
    def _neck_frame(self):
        r = self.rig
        a = r.head["neck01"]
        b = r.head["head"]
        axis = (b - a) / np.linalg.norm(b - a)
        fwd = np.array([0.0, 0.0, 1.0])
        fwd = fwd - axis * (fwd @ axis)
        fwd /= np.linalg.norm(fwd)
        side = np.cross(axis, fwd)
        return a, axis, fwd, side

    def knit_lines(self, theta):
        """World heights (dm) of the knit's hem and roll top at angle theta (0 = front)."""
        c = np.cos(theta)
        front = np.exp(-(np.angle(np.exp(1j * theta)) / 0.40) ** 2)
        hem = 6.98 - 0.10 * (c > 0) * c - 1.02 * front
        top = 7.34 + 0.20 * (1 - c) / 2
        return hem, top

    def _knit_build(self):
        a, axis, fwd, side = self._neck_frame()
        theta = np.arange(KNIT_SEG) * 2 * np.pi / KNIT_SEG
        rows = []
        for t in KNIT_T:
            ring = []
            for th in theta:
                hem, top = self.knit_lines(th)
                y = hem + (top - hem) * t
                # Axis point at this world height, ray out at angle theta.
                o = a + axis * ((y - a[1]) / axis[1])
                d = np.cos(th) * fwd + np.sin(th) * side
                d = d - axis * (d @ axis)
                ring.append((o, d / np.linalg.norm(d)))
            rows.append(ring)
        o = np.array([[r[0] for r in row] for row in rows]).reshape(-1, 3)
        d = np.array([[r[1] for r in row] for row in rows]).reshape(-1, 3)
        hit = first_hits(self.rest, uvgl_tris(self.full_fv), o, d)
        assert not np.isnan(hit).any(), "knit rays missed the neck"
        hit = hit.reshape(len(KNIT_T), KNIT_SEG, 3)
        dirs = d.reshape(len(KNIT_T), KNIT_SEG, 3)
        # Thickness: tight under the shirt, a thick rolled band above the collar.
        t = np.array(KNIT_T)[:, None]
        front = np.exp(-(np.angle(np.exp(1j * theta)) / 0.40) ** 2)[None, :]
        thick = 0.022 + 0.085 * smooth(0.30, 0.78, t) * (1 - 0.35 * front * (1 - smooth(0.55, 0.9, t)))
        outer = hit + dirs * thick[..., None]
        # A lip folds back to the neck at the top of the roll.
        lip = hit[-1] + dirs[-1] * 0.012 + axis * (-0.006)
        verts = np.concatenate([outer.reshape(-1, 3), lip], 0)
        R = len(KNIT_T)
        faces, uvs = [], []
        vv = list(KNIT_T) + [1.06]
        for r in range(R):
            for k in range(KNIT_SEG):
                k2 = (k + 1) % KNIT_SEG
                i0, i1 = r * KNIT_SEG + k, r * KNIT_SEG + k2
                j0, j1 = (r + 1) * KNIT_SEG + k, (r + 1) * KNIT_SEG + k2
                faces.append([i0, i1, j1, j0])
                u0, u1 = k / KNIT_SEG, (k + 1) / KNIT_SEG
                uvs.append([[u0, vv[r] / 1.06], [u1, vv[r] / 1.06], [u1, vv[r + 1] / 1.06], [u0, vv[r + 1] / 1.06]])
        self.knit_rest = verts
        self.knit_faces = np.array(faces)
        self.knit_uv = np.array(uvs, np.float32)
        # Bind the knit to the base skin so it follows the posed neck.
        self.knit_bind = bind_points(self.rest, uvgl_tris(self.full_fv), verts)
        # Skin under the knit is never seen: drop it from the body. A vertex is covered when
        # it lies within the knit's height span at its angle and close to the neck surface
        # the rays found there (so the chin and jaw above the roll are kept).
        rows_y = hit[..., 1]                                            # (R, SEG)
        rows_r = np.linalg.norm(hit - (a + axis * ((hit - a) @ axis)[..., None]), axis=-1)
        rel = self.rest - a
        hgt = rel @ axis
        radial = rel - np.outer(hgt, axis)
        rr = np.linalg.norm(radial, axis=1)
        th_v = np.arctan2(radial @ side, radial @ fwd)
        col = np.round(np.mod(th_v, 2 * np.pi) / (2 * np.pi) * KNIT_SEG).astype(int) % KNIT_SEG
        y = self.rest[:, 1]
        r_at = np.array([np.interp(yy, rows_y[:, c], rows_r[:, c]) for yy, c in zip(y, col)])
        y_lo = rows_y[0, col] + 0.02
        y_hi = rows_y[-1, col] - 0.04
        self.under_knit = (y > y_lo) & (y < y_hi) & (np.abs(rr - r_at) < 0.06)

    # ---------------------------------------------------------------- parts
    def body_keep(self):
        delete = np.zeros(self.n, bool)
        delete[list(self.cloth.delete)] = True
        delete |= self.under_knit
        return ~np.all(delete[self.fv], axis=1)

    def hi_parts(self, angles, expr=None):
        v = self.rest.copy()
        for k, w in (expr or {}).items():
            if w:
                v = v + w * self.morphs[k]
        n = self.normals(v, self.fv)
        v = v + n * self.hair_t[:, None]
        posed, rot = self.rig.pose(v, angles)
        out = {}
        keep = self.body_keep()
        out["body_hi"] = self._part(posed, self.fv[keep], self.ft[keep], self.vt)
        pos = self.eyes_hi.fit(posed, rot, rest=self.rest)
        fv = np.array([f + [f[-1]] * (4 - len(f)) for f in self.eyes_hi.fv])
        ft = np.array([f + [f[-1]] * (4 - len(f)) for f in self.eyes_hi.ft])
        cu = self.eyes_hi.vt[ft].mean(1)
        k = ~((cu[:, 0] > 0.85) & (cu[:, 1] < 0.15))
        out["eyes_hi"] = self._part(pos, fv[k], ft[k], self.eyes_hi.vt)
        pos = self.cloth.fit(posed, rot, rest=self.rest)
        fv = np.array([f + [f[-1]] * (4 - len(f)) for f in self.cloth.fv])
        ft = np.array([f + [f[-1]] * (4 - len(f)) for f in self.cloth.ft])
        out["cloth_hi"] = self._part(pos, fv, ft, self.cloth.vt)
        # The knit follows the posed skin (without the hair shell offset, which is zero there).
        kp = apply_bind(posed, uvgl_tris(self.full_fv), self.knit_bind)
        out["knit_hi"] = {"pos": mh.to_blender(kp).astype(np.float32), "faces": self.knit_faces.astype(np.int32),
                          "uv": self.knit_uv}
        self.last = (v, posed, rot)
        return out

    def build(self, angles, expr=None, deleted=True):
        hi = self.hi_parts(angles, expr)
        out = dict(hi)
        if self.binds is not None:
            for part in ("body", "eyes", "cloth", "knit"):
                h = hi[f"{part}_hi"]
                b = {k[len(part) + 1:]: v for k, v in self.binds.items() if k.startswith(part + ".")}
                pos = apply_bind(h["pos"], uvgl_tris(h["faces"]), b)
                out[f"{part}_lo"] = {"pos": pos.astype(np.float32), "faces": self.lo_rest[f"{part}.faces"],
                                     "uv": self.lo_rest[f"{part}.uv"]}
        return out

    def weights(self, parts):
        """Per-vertex decimation weights for the detailed rest parts (1 = keep detail)."""
        w = {}
        p = parts["body_hi"]["pos"] / 0.1      # back to dm: x, -z, y
        x, y, z = p[:, 0], p[:, 2], -p[:, 1]
        ey = self.ey
        face = smooth(0.1, 0.6, z) * smooth(ey - 1.35, ey - 1.05, y) * (1 - smooth(ey + 0.45, ey + 0.65, y))
        eyes = np.exp(-(((np.abs(x) - abs(self.eye_l[0])) / 0.32) ** 2 + ((y - ey) / 0.18) ** 2))
        mouth = np.exp(-((x / 0.4) ** 2 + ((y - self.mouth_y) / 0.14) ** 2)) * smooth(0.8, 1.2, z)
        head = (y > ey - 1.6).astype(float)
        w["body"] = np.clip(0.25 * head + 0.55 * face + 0.5 * eyes + 0.4 * mouth, 0, 1)
        q = parts["cloth_hi"]["pos"] / 0.1
        cy = q[:, 2]
        w["cloth"] = np.clip(smooth(4.0, 5.6, cy) * 0.8 + 0.2 * smooth(6.6, 7.1, cy), 0, 1)
        return w

    def textures(self):
        return {"skin": str(AR / "tex/skin_albedo.png"), "eyes": str(AR / "tex/eye_albedo.png"),
                "cloth": str(AR / "tex/cloth_albedo.png"), "knit": str(AR / "tex/knit_albedo.png")}

    def fields(self):
        f = super().fields()
        n = self.normals(self.rest, self.fv)
        f["nrm"] = n.astype(np.float32)
        f["shell"] = (self.rest + n * self.hair_t[:, None]).astype(np.float32)
        f["hair_t"] = self.hair_t.astype(np.float32)
        f["eye_l"] = self.eye_l.astype(np.float32)
        f["eye_r"] = self.eye_r.astype(np.float32)
        return f


# -------------------------------------------------------------------- binding helpers
def closest_on_tris(a, b, c, p):
    """Closest points on triangles (a, b, c) to points p, all (n, 3). Returns points and barycentrics."""
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = np.einsum("ij,ij->i", ab, ap), np.einsum("ij,ij->i", ac, ap)
    bp = p - b
    d3, d4 = np.einsum("ij,ij->i", ab, bp), np.einsum("ij,ij->i", ac, bp)
    cp = p - c
    d5, d6 = np.einsum("ij,ij->i", ab, cp), np.einsum("ij,ij->i", ac, cp)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    den = np.where(np.abs(va + vb + vc) < 1e-30, 1e-30, va + vb + vc)
    v = vb / den
    w = vc / den
    bary = np.stack([1 - v - w, v, w], 1)
    # Regions outside the face (Ericson, Real-Time Collision Detection 5.1.5).
    def setb(mask, val):
        bary[mask] = val[mask] if np.ndim(val) == 2 else val
    m = (d1 <= 0) & (d2 <= 0)
    setb(m, np.array([1.0, 0, 0]))
    m2 = (d3 >= 0) & (d4 <= d3) & ~m
    setb(m2, np.array([0, 1.0, 0]))
    m3 = (d6 >= 0) & (d5 <= d6) & ~m & ~m2
    setb(m3, np.array([0, 0, 1.0]))
    done = m | m2 | m3
    t = d1 / np.where(np.abs(d1 - d3) < 1e-30, 1e-30, d1 - d3)
    m4 = (vc <= 0) & (d1 >= 0) & (d3 <= 0) & ~done
    setb(m4, np.stack([1 - t, t, 0 * t], 1))
    done |= m4
    t = d2 / np.where(np.abs(d2 - d6) < 1e-30, 1e-30, d2 - d6)
    m5 = (vb <= 0) & (d2 >= 0) & (d6 <= 0) & ~done
    setb(m5, np.stack([1 - t, 0 * t, t], 1))
    done |= m5
    t = (d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) < 1e-30, 1e-30, (d4 - d3) + (d5 - d6))
    m6 = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0) & ~done
    setb(m6, np.stack([0 * t, 1 - t, t], 1))
    q = a * bary[:, :1] + b * bary[:, 1:2] + c * bary[:, 2:3]
    return q, bary


def bind_points(pos, tris, pts, k=24):
    """Nearest point on a triangle mesh for each query point: (tri index, barycentrics, normal offset)."""
    pos = np.asarray(pos, np.float64)
    pts = np.asarray(pts, np.float64)
    cen = pos[tris].mean(1)
    _, cand = cKDTree(cen).query(pts, k=min(k, len(tris)))
    best_d = np.full(len(pts), np.inf)
    best_t = np.zeros(len(pts), int)
    best_b = np.zeros((len(pts), 3))
    best_q = np.zeros((len(pts), 3))
    for j in range(cand.shape[1]):
        t = cand[:, j]
        q, bary = closest_on_tris(pos[tris[t, 0]], pos[tris[t, 1]], pos[tris[t, 2]], pts)
        dd = np.linalg.norm(pts - q, axis=1)
        m = dd < best_d
        best_d[m], best_t[m], best_b[m], best_q[m] = dd[m], t[m], bary[m], q[m]
    a, b, c = (pos[tris[best_t, i]] for i in range(3))
    n = np.cross(b - a, c - a)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    off = np.einsum("ij,ij->i", pts - best_q, n)
    return {"tri": best_t.astype(np.int32), "bary": best_b.astype(np.float32), "off": off.astype(np.float32)}


def first_hits(pos, tris, o, d):
    """First forward hit of each ray (o, d) on the mesh (Moller-Trumbore, brute force)."""
    a, b, c = pos[tris[:, 0]], pos[tris[:, 1]], pos[tris[:, 2]]
    e1, e2 = b - a, c - a
    out = np.full((len(o), 3), np.nan)
    for i in range(len(o)):
        pv = np.cross(d[i], e2)
        det = np.einsum("ij,ij->i", e1, pv)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        tv = o[i] - a
        u = np.einsum("ij,ij->i", tv, pv) * inv
        qv = np.cross(tv, e1)
        v = (qv @ d[i]) * inv
        t = np.einsum("ij,ij->i", e2, qv) * inv
        m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
        if m.any():
            out[i] = o[i] + d[i] * t[m].min()
    return out


def apply_bind(pos, tris, b):
    t = tris[b["tri"]]
    a, bb, c = pos[t[:, 0]], pos[t[:, 1]], pos[t[:, 2]]
    w = b["bary"]
    p = a * w[:, :1] + bb * w[:, 1:2] + c * w[:, 2:3]
    n = np.cross(bb - a, c - a)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return p + n * b["off"][:, None]


def uvgl_tris(f):
    """Quads (or padded triangles) -> triangles, dropping degenerate halves."""
    f = np.asarray(f)
    if f.shape[1] == 3:
        return f
    t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]], 0)
    ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    return t[ok]



# Display budget in triangles per connected component (about 7,500 for the whole man).
BUDGET = {"head": 3100, "hand": 330, "foot": 60, "shirt": 2700, "jeans": 300, "eye": 120}


def components(faces, n):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    f = np.asarray(faces)
    rows = np.concatenate([f[:, i] for i in range(f.shape[1])])
    cols = np.concatenate([f[:, (i + 1) % f.shape[1]] for i in range(f.shape[1])])
    g = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n))
    _, lab = connected_components(g, directed=False)
    return lab[f[:, 0]]


def budget(part, d):
    """Per-face component ids and per-component triangle targets (-1: hidden, dropped from display)."""
    pos, faces = d["pos"], d["faces"]
    comp = components(faces, len(pos))
    ids = np.unique(comp)
    targets = np.zeros(ids.max() + 1, np.int32)
    out = np.full(len(faces), -1, np.int32)
    for c in ids:
        m = comp == c
        q = pos[np.unique(faces[m])]
        zmax, zmean = q[:, 2].max(), q[:, 2].mean()
        if part == "body":
            if zmax > 0.9:
                kind = "head"
            elif zmax < 0.75 and q[:, 2].min() > 0.5:
                kind = None          # skin ring under the shirt collar and knit
            elif zmean > 0.0:
                kind = "hand"
            else:
                kind = "foot"
        elif part == "cloth":
            kind = "shirt" if zmean > 0.1 else "jeans"
        elif part == "eyes":
            kind = "eye"
        else:
            kind = "keep"
        if kind is None:
            continue
        out[m] = c
        targets[c] = BUDGET.get(kind, 0)
    return out, targets


def save(path, parts, extra=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    flat = {f"{k}.{kk}": vv for k, d in parts.items() for kk, vv in d.items()}
    flat.update(extra or {})
    np.savez_compressed(path, **flat)


def tri_count(faces):
    return int(sum(len(set(map(int, f))) - 2 for f in faces))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "rest"
    ch = ARCharacter()
    if cmd == "rest":
        parts = ch.hi_parts({})
        w = ch.weights(parts)
        extra = {f"{k}.weight": v.astype(np.float32) for k, v in w.items()}
        for part in ("body", "cloth", "eyes", "knit"):
            comp, targets = budget(part, parts[f"{part}_hi"])
            extra[f"{part}.comp"], extra[f"{part}.targets"] = comp, targets
        save(CHAR / "rest.npz", parts, extra)
        np.savez_compressed(CHAR / "fields.npz", **ch.fields())
        print(json.dumps({k: [len(v["pos"]), tri_count(v["faces"])] for k, v in parts.items()}))
    elif cmd == "bind":
        rest = ch.hi_parts({})
        lo = dict(np.load(CHAR / "lo_rest.npz"))
        out = {}
        total = 0
        for part in ("body", "eyes", "cloth", "knit"):
            h = rest[f"{part}_hi"]
            b = bind_points(h["pos"].astype(np.float64), uvgl_tris(h["faces"]), lo[f"{part}.pos"].astype(np.float64))
            for k, v in b.items():
                out[f"{part}.{k}"] = v
            n = len(lo[f"{part}.faces"])
            total += n
            print(part, "display triangles", n, "max |offset| mm", float(np.abs(b["off"]).max() * 1000))
        np.savez_compressed(CHAR / "bind.npz", **out)
        print("total display triangles", total)


if __name__ == "__main__":
    main()
