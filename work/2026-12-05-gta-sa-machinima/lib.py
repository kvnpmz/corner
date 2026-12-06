"""Shared geometry + software-rasteriser library for the SPEC-CHARACTER-9 build.

No GPU, no blender: everything is numpy.  Coordinates are metres, Y up, +Z toward
the viewer (the face looks down +Z).
"""
import numpy as np


# ---------------------------------------------------------------- loading ----
def load_obj(path):
    V, F = [], []
    for line in open(path, errors="ignore"):
        if line.startswith("v "):
            V.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("f "):
            idx = [int(p.split("/")[0]) - 1 for p in line.split()[1:]]
            for k in range(1, len(idx) - 1):          # fan-triangulate quads
                F.append([idx[0], idx[k], idx[k + 1]])
    return np.array(V, np.float64), np.array(F, np.int64)


def load_glb_parts(path):
    """Return list of (name, verts, tris, vertex_colours) for a vertex-coloured GLB."""
    import trimesh
    sc = trimesh.load(path, force="scene")
    out = []
    for name, g in sc.geometry.items():
        col = getattr(g.visual, "vertex_colors", None)
        if col is None or len(col) != len(g.vertices):
            col = np.full((len(g.vertices), 4), 200, np.uint8)
        out.append((name, np.asarray(g.vertices, np.float64),
                    np.asarray(g.faces, np.int64),
                    np.asarray(col, np.float64)[:, :3] / 255.0))
    return out


# -------------------------------------------------------------- geometry ----
def face_normals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    return n / np.maximum(ln, 1e-12)


def vertex_normals(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    vn = np.zeros_like(V)
    for k in range(3):
        np.add.at(vn, F[:, k], fn)
    ln = np.linalg.norm(vn, axis=1, keepdims=True)
    return vn / np.maximum(ln, 1e-12)


def decimate(V, F, target):
    import fast_simplification
    if len(F) <= target:
        return V, F
    ratio = target / len(F)
    v2, f2 = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32),
                                          target_reduction=1.0 - ratio)
    # simplify() may undershoot; one more pass if far off
    if len(f2) > target:
        v2, f2 = fast_simplification.simplify(v2, f2, target_reduction=1.0 - target / len(f2))
    v2 = np.asarray(v2, np.float64); f2 = np.asarray(f2, np.int64)
    if len(v2) == 3 * len(f2):                       # unindexed output: weld it
        vq = np.round(v2, 6)
        uv, inv = np.unique(vq, axis=0, return_inverse=True)
        f2 = inv[f2]
        v2 = uv
    return v2, f2


def decimate_colored(V, F, C, target):
    """Decimate and carry per-vertex colour across by nearest source vertex."""
    from scipy.spatial import cKDTree
    V2, F2 = decimate(V, F, target)
    _, idx = cKDTree(V).query(V2)
    return V2, F2, C[idx]


def cut_plane(V, F, keep):
    """Keep faces whose centroid satisfies keep(centroid).  Returns compacted mesh."""
    c = V[F].mean(1)
    m = keep(c)
    F2 = F[m]
    used = np.unique(F2)
    remap = -np.ones(len(V), np.int64)
    remap[used] = np.arange(len(used))
    return V[used], remap[F2]


# ------------------------------------------------------------ rasteriser ----
def look_at(eye, target, up=(0, 1, 0)):
    eye, target, up = map(lambda a: np.array(a, float), (eye, target, up))
    f = target - eye; f /= np.linalg.norm(f)
    r = np.cross(f, up); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    M = np.eye(4)
    M[:3, :3] = np.stack([r, u, -f])
    M[:3, 3] = -M[:3, :3] @ eye
    return M


def project(V, cam, W, H, fov_deg=26.0):
    """pinhole projection -> pixel coords + view depth."""
    P = np.c_[V, np.ones(len(V))] @ cam.T
    vz = -P[:, 2]
    fl = (H * 0.5) / np.tan(np.deg2rad(fov_deg) * 0.5)
    x = W * 0.5 + fl * P[:, 0] / np.maximum(vz, 1e-6)
    y = H * 0.5 - fl * P[:, 1] / np.maximum(vz, 1e-6)
    return np.stack([x, y], 1), vz


def raster(V, F, W, H, cam, fov_deg=26.0, vertex_rgb=None, uvs=None, tex=None,
           shade=True, light=(-0.45, 0.75, 0.75), ambient=0.42, spec=0.0,
           bg=(16, 16, 16), normal_mode="vertex", flat_attr=None, bilinear=True):
    """Z-buffered triangle raster.

    vertex_rgb: (N,3) float 0..1 per-vertex colour
    uvs + tex: (N,2) per-vertex uv and (h,w,3) uint8/float texture
    Returns float image (H,W,3) 0..255 plus depth buffer.
    """
    Pv = np.c_[V, np.ones(len(V))] @ cam.T
    vz = -Pv[:, 2]
    fl = (H * 0.5) / np.tan(np.deg2rad(fov_deg) * 0.5)
    sx = W * 0.5 + fl * Pv[:, 0] / np.maximum(vz, 1e-6)
    sy = H * 0.5 - fl * Pv[:, 1] / np.maximum(vz, 1e-6)
    img = np.empty((H, W, 3), np.float32)
    img[:] = np.array(bg, np.float32)
    zbuf = np.full((H, W), 1e9, np.float32)
    tan_ = np.tan(np.deg2rad(fov_deg) * 0.5)
    L = np.array(light, float); L /= np.linalg.norm(L)
    if normal_mode == "vertex":
        vn = vertex_normals(V, F)
    else:
        fn = face_normals(V, F)

    # per-triangle loop (small meshes: <=4k tris)
    x0 = np.floor(np.minimum.reduce([sx[F[:, 0]], sx[F[:, 1]], sx[F[:, 2]]])).astype(int)
    x1 = np.ceil(np.maximum.reduce([sx[F[:, 0]], sx[F[:, 1]], sx[F[:, 2]]])).astype(int)
    y0 = np.floor(np.minimum.reduce([sy[F[:, 0]], sy[F[:, 1]], sy[F[:, 2]]])).astype(int)
    y1 = np.ceil(np.maximum.reduce([sy[F[:, 0]], sy[F[:, 1]], sy[F[:, 2]]])).astype(int)
    for t in range(len(F)):
        if vz[F[t]].min() <= 1e-3:
            continue
        if x1[t] < 0 or y1[t] < 0 or x0[t] >= W or y0[t] >= H:
            continue
        ax, bx, cx = sx[F[t]]; ay, by, cy = sy[F[t]]
        area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(area) < 1e-9:
            continue
        xs0, xs1 = max(x0[t], 0), min(x1[t] + 1, W)
        ys0, ys1 = max(y0[t], 0), min(y1[t] + 1, H)
        if xs1 <= xs0 or ys1 <= ys0:
            continue
        X, Y = np.meshgrid(np.arange(xs0, xs1) + 0.5, np.arange(ys0, ys1) + 0.5)
        w0 = ((bx - X) * (cy - Y) - (cx - X) * (by - Y)) / area
        w1 = ((cx - X) * (ay - Y) - (ax - X) * (cy - Y)) / area
        w2 = 1.0 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not m.any():
            continue
        iz = w0 / vz[F[t, 0]] + w1 / vz[F[t, 1]] + w2 / vz[F[t, 2]]
        z = 1.0 / iz
        sub = zbuf[ys0:ys1, xs0:xs1]
        m &= z < sub
        if not m.any():
            continue
        zi = np.where(m, z, 1e9)
        cnt = m.sum()
        cols = np.zeros((cnt, 3), np.float32)
        b0, b1, b2 = (w0[m] / vz[F[t, 0]]) * z[m], (w1[m] / vz[F[t, 1]]) * z[m], (w2[m] / vz[F[t, 2]]) * z[m]
        if tex is not None and uvs is not None:
            u = b0 * uvs[F[t, 0], 0] + b1 * uvs[F[t, 1], 0] + b2 * uvs[F[t, 2], 0]
            v = b0 * uvs[F[t, 0], 1] + b1 * uvs[F[t, 1], 1] + b2 * uvs[F[t, 2], 1]
            th, tw = tex.shape[:2]
            if bilinear:
                uu = np.clip(u * tw - 0.5, 0, tw - 1.001)
                vv = np.clip(v * th - 0.5, 0, th - 1.001)
                u0 = uu.astype(int); v0 = vv.astype(int)
                fu = (uu - u0)[:, None]; fv = (vv - v0)[:, None]
                cols = (tex[v0, u0] * (1 - fu) * (1 - fv) + tex[v0, u0 + 1] * fu * (1 - fv)
                        + tex[v0 + 1, u0] * (1 - fu) * fv + tex[v0 + 1, u0 + 1] * fu * fv)
                cols = cols.astype(np.float32)
            else:
                ui = np.clip((u * tw).astype(int), 0, tw - 1)
                vi = np.clip((v * th).astype(int), 0, th - 1)
                cols = tex[vi, ui].astype(np.float32)
        elif vertex_rgb is not None:
            for k, b in enumerate((b0, b1, b2)):
                cols += b[:, None] * vertex_rgb[F[t, k]][None, :]
        else:
            cols[:] = 200.0
        if shade:
            if normal_mode == "vertex":
                n = np.zeros((cnt, 3))
                for k, b in enumerate((b0, b1, b2)):
                    n += b[:, None] * vn[F[t, k]][None, :]
            else:
                n = np.repeat(fn[t][None, :], cnt, 0)
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            # light in view space -> world: camera rotation transpose
            R = cam[:3, :3].T
            nv = n @ R.T
            d = np.clip(nv @ L, 0, 1)
            factor = ambient + (1 - ambient) * d
            cols = cols * factor[:, None]
        tmp = img[ys0:ys1, xs0:xs1]
        tmp[m] = cols
        img[ys0:ys1, xs0:xs1] = tmp
        zbuf[ys0:ys1, xs0:xs1] = np.minimum(sub, zi)
    return np.clip(img, 0, 255), zbuf


# ------------------------------------------------------- 16-bit dithering ----
BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16.0


def bayer(h, w):
    t = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    return t


def rgb565(img, dither=True, levels=(32, 64, 32)):
    """Quantise to RGB565 (5/6/5 bits) with a 4x4 ordered dither."""
    a = np.asarray(img, np.float32)
    h, w = a.shape[:2]
    t = (bayer(h, w)[..., None] - 0.5) if dither else np.zeros((h, w, 1), np.float32)
    out = np.empty_like(a)
    for c, n in enumerate(levels):
        step = 255.0 / (n - 1)
        out[..., c] = (np.round(np.clip(a[..., c] + t[..., 0] * step, 0, 255) / step)
                       * step)
    return np.clip(out, 0, 255)
