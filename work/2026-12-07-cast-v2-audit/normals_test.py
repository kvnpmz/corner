"""normals_test.py - is the hard banding from the PAINT or from the FLAT SHADING?

ramp_check.py showed the atlas's own face region is already soft (edge p95 8.2/255, and blurring
only lowers it). But the delivered face measures 30/255. So the steps are not in the paint.

This tests the other candidate: cast_export.py flattens the mesh to "one corner per triangle"
because "the era is flat-shaded", so every triangle carries ONE normal and the head renders as
~34 wedge-shaped bands. If the banding is that, then averaging the normals per VERTEX (Gouraud /
smooth shading, which the PS2 did support and which the ps2_refstyle characters clearly use)
should collapse the step size without changing a single triangle.

Method: load the exported GLB, rebuild per-vertex (area-weighted) normals, render both ways with
the same camera and light, and measure edge p95 on the face. Same geometry, same texture, same
light - only the normal source differs. That is the whole experiment.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, "/workspace/work/2026-12-07-cast-v2-audit/kit")
import glb

GLB = "/workspace/work/2026-12-06-gta-sa-corner/media/cast/carl.glb"


def load():
    js, b = glb.read(GLB)
    prims = []
    for m in js["meshes"]:
        for p in m["primitives"]:
            A = p["attributes"]
            P = glb.accessor(js, b, A["POSITION"]).astype(np.float64)
            UV = glb.accessor(js, b, A["TEXCOORD_0"]).astype(np.float64) if "TEXCOORD_0" in A else None
            N = glb.accessor(js, b, A["NORMAL"]).astype(np.float64) if "NORMAL" in A else None
            I = glb.accessor(js, b, p["indices"]).ravel().astype(np.int64)
            prims.append(dict(P=P, F=I.reshape(-1, 3), UV=UV, N=N, M=p["material"]))
    tex = None
    if js.get("textures"):
        t = js["textures"][js["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
        img = js["images"][t["source"]]
        bv = js["bufferViews"][img["bufferView"]]
        data = b[bv["byteOffset"]:bv["byteOffset"] + bv["byteLength"]]
        import io
        tex = np.asarray(Image.open(io.BytesIO(data)).convert("RGBA")) / 255.0
    return prims, tex


def vertex_normals(P, F):
    """Area-weighted vertex normals, as a smooth-shaded exporter would write them.  The GLB is
    flattened (one vertex per corner), so vertices are welded by position first."""
    key = np.round(P, 5)
    ids = {}
    vmap = np.zeros(len(P), np.int64)
    for i, p in enumerate(key):
        vmap[i] = ids.setdefault((p[0], p[1], p[2]), len(ids))
    N = np.zeros((len(ids), 3))
    tri = P[F]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])   # magnitude = 2*area
    for c in range(3):
        np.add.at(N, vmap[F[:, c]], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    return N[vmap]


def render(prims, tex, W, H, yaw, N_override=None, amb=0.86,
           lights=((np.array([-0.45, 0.55, 0.70]), 0.30),)):
    img = np.full((H, W, 3), np.array([0.16, 0.17, 0.18], np.float32), np.float32)
    z = np.full((H, W), 1e9, np.float32)
    f = W * 50.0 / 36.0 * 1.6
    dist = 1.30
    target = np.array([0, 1.66, 0])
    cy_, sy_ = math.cos(math.radians(180.0 + yaw)), math.sin(math.radians(180.0 + yaw))
    R = np.array([[cy_, 0, sy_], [0, 1, 0], [-sy_, 0, cy_]])
    tH, tW = tex.shape[0], tex.shape[1]
    for pr in prims:
        V = (pr["P"] - target) @ R.T
        Nl = (N_override[pr["M"]] if N_override else pr["N"])
        Nv = Nl @ R.T if Nl is not None else None
        for fi in range(len(pr["F"])):
            i0, i1, i2 = pr["F"][fi]
            zz0, zz1, zz2 = V[i0, 2] + dist, V[i1, 2] + dist, V[i2, 2] + dist
            if min(zz0, zz1, zz2) < 0.05:
                continue
            x0, y0 = W / 2 + f * V[i0, 0] / zz0, H / 2 - f * V[i0, 1] / zz0
            x1, y1 = W / 2 + f * V[i1, 0] / zz1, H / 2 - f * V[i1, 1] / zz1
            x2, y2 = W / 2 + f * V[i2, 0] / zz2, H / 2 - f * V[i2, 1] / zz2
            minx, maxx = int(max(0, math.floor(min(x0, x1, x2)))), int(min(W - 1, math.ceil(max(x0, x1, x2))))
            miny, maxy = int(max(0, math.floor(min(y0, y1, y2)))), int(min(H - 1, math.ceil(max(y0, y1, y2))))
            if minx > maxx or miny > maxy:
                continue
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(area) < 1e-9:
                continue
            PX, PY = np.meshgrid(np.arange(minx, maxx + 1) + 0.5, np.arange(miny, maxy + 1) + 0.5)
            w0 = ((x1 - PX) * (y2 - PY) - (x2 - PX) * (y1 - PY)) / area
            w1 = ((x2 - PX) * (y0 - PY) - (x0 - PX) * (y2 - PY)) / area
            w2 = 1.0 - w0 - w1
            m = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not m.any():
                continue
            depth = 1.0 / np.maximum(w0 / zz0 + w1 / zz1 + w2 / zz2, 1e-6)
            sub = z[miny:maxy + 1, minx:maxx + 1]
            mm = m & (depth < sub)
            if not mm.any():
                continue
            # shading: per-face normal OR interpolated per-vertex normals
            if Nv is not None and N_override is not None:
                n = (w0[..., None] * Nv[i0] + w1[..., None] * Nv[i1] + w2[..., None] * Nv[i2])
                n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
                sh = amb + sum(k * np.maximum(0.0, n @ (L / np.linalg.norm(L)))
                               for (L, k) in lights)
            else:
                n = np.cross(V[i1] - V[i0], V[i2] - V[i0])
                ln = np.linalg.norm(n)
                sh = amb if ln < 1e-12 else amb + sum(
                    k * max(0.0, float(np.dot(n / ln, L / np.linalg.norm(L)))) for (L, k) in lights)
            uu = w0 * pr["UV"][i0, 0] + w1 * pr["UV"][i1, 0] + w2 * pr["UV"][i2, 0]
            vv = w0 * pr["UV"][i0, 1] + w1 * pr["UV"][i1, 1] + w2 * pr["UV"][i2, 1]
            tx = np.mod((uu * tW).astype(np.int32), tW)
            ty = np.clip((vv * tH).astype(np.int32), 0, tH - 1)
            tc = tex[ty, tx, :3] * (sh[..., None] if np.ndim(sh) else sh)
            img[miny:maxy + 1, minx:maxx + 1][mm] = np.clip(tc[mm], 0, 1)
            z[miny:maxy + 1, minx:maxx + 1][mm] = depth[mm]
    return np.clip(img, 0, 1)


def edge_stats(img, box):
    x0, y0, x1, y1 = box
    s = img[y0:y1, x0:x1]
    lum = 0.299 * s[..., 0] + 0.587 * s[..., 1] + 0.114 * s[..., 2]
    r, g, b = s[..., 0], s[..., 1], s[..., 2]
    skin = (r > g) & (g > b) & (r - b > 0.04) & (lum > 0.12)
    d = []
    for y in range(1, lum.shape[0] - 1):
        mm = skin[y, 1:-1] & skin[y, :-2] & skin[y, 2:]
        if mm.sum() >= 8:
            d.append(np.abs(lum[y, 2:] - lum[y, :-2])[mm])
    d = np.concatenate(d)
    return np.percentile(d, 95) * 255, float((d * 255 > 6).mean())


prims, tex = load()
# smooth normals per material band
smooth = {}
for pr in prims:
    smooth[pr["M"]] = vertex_normals(pr["P"], pr["F"])

W = H = 512
flat = render(prims, tex, W, H, 0)
sm = render(prims, tex, W, H, 0, N_override=smooth)
Image.fromarray((flat * 255).astype(np.uint8)).save(
    "/workspace/work/2026-12-07-cast-v2-audit/norm_flat.png")
Image.fromarray((sm * 255).astype(np.uint8)).save(
    "/workspace/work/2026-12-07-cast-v2-audit/norm_smooth.png")
box = (150, 120, 370, 350)
print("same mesh, same atlas, same light; only the normal source differs")
print("  FLAT   (what ships): edge p95 %5.1f/255  step_share %.3f" % edge_stats(flat, box))
print("  SMOOTH (per-vertex): edge p95 %5.1f/255  step_share %.3f" % edge_stats(sm, box))
