"""preview.py - a small software renderer, so a face can be looked at in a second instead of
in a minute of raea.

It is not the film's renderer and never becomes one: raea draws the film.  This exists so the
cast can be iterated on (turnaround, close-up, 200 % crop) without waiting for a 900-frame
render, and so a claim about a face is checked against a picture before it reaches the engine.

Flat per-face shading, ambient 0.86 + one key + a weak fill, NO specular anywhere, nearest
texture sampling: the same rendering model the era used, which is why a preview from here and a
frame from raea agree about the face.

usage: python3 kit/preview.py --glb media/cast/carl.glb --shot bust --out stills/carl.png
"""
import argparse
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glb

AMB = 0.86
LIGHTS = [(np.array([-0.45, 0.55, 0.70]), 0.30), (np.array([0.55, -0.35, 0.30]), 0.06)]


def load_glb(path):
    js, b = glb.read(path)
    prims = []
    for m in js["meshes"]:
        for p in m["primitives"]:
            A = p["attributes"]
            P = glb.accessor(js, b, A["POSITION"]).astype(np.float64)
            N = glb.accessor(js, b, A["NORMAL"]).astype(np.float64) if "NORMAL" in A else None
            UV = glb.accessor(js, b, A["TEXCOORD_0"]).astype(np.float64) if "TEXCOORD_0" in A else None
            I = glb.accessor(js, b, p["indices"]).ravel().astype(np.int64)
            prims.append(dict(P=P, N=N, UV=UV, F=I.reshape(-1, 3), M=p["material"]))
    tex = None
    if js.get("textures"):
        t = js["textures"][js["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
        img = js["images"][t["source"]]
        bv = js["bufferViews"][img["bufferView"]]
        data = b[bv["byteOffset"]:bv["byteOffset"] + bv["byteLength"]]
        tex = np.asarray(Image.open(__import__("io").BytesIO(data)).convert("RGBA")) / 255.0
    return prims, tex


def render(prims, tex, W, H, yaw, pitch, f, cx, cy, target=(0, 1.5, 0), dist=2.0,
           bg=(0.16, 0.17, 0.18), amb=AMB, lights=LIGHTS, ymin=-9, ymax=9, shade=True):
    """Perspective camera: the figure is turned by `yaw`, the camera sits `dist` metres in
    front of `target` and looks along +z, `f` is the focal length in pixels."""
    img = np.full((H, W, 3), np.array(bg, np.float32), np.float32)
    z = np.full((H, W), 1e9, np.float32)
    # the camera sits at -z and the cast is built facing +z, so yaw=0 would be a view of the
    # BACK.  Turn the model to the lens first: yaw=0 is the face, yaw=18 the three-quarter
    # close-up, yaw=180 the back of the head.
    cy_, sy_ = math.cos(math.radians(180.0 + yaw)), math.sin(math.radians(180.0 + yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    R = np.array([[cy_, 0, sy_], [0, 1, 0], [-sy_, 0, cy_]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    tH, tW = (tex.shape[0], tex.shape[1]) if tex is not None else (1, 1)
    T = np.array(target, np.float64)
    for pr in prims:
        V = (pr["P"] - T) @ R.T
        keep = (pr["P"][:, 1] >= ymin) & (pr["P"][:, 1] <= ymax)
        for fi in range(len(pr["F"])):
            i0, i1, i2 = pr["F"][fi]
            if not (keep[i0] or keep[i1] or keep[i2]):
                continue
            zz0, zz1, zz2 = V[i0, 2] + dist, V[i1, 2] + dist, V[i2, 2] + dist
            if min(zz0, zz1, zz2) < 0.05:
                continue
            x0, y0 = cx + f * V[i0, 0] / zz0, cy - f * V[i0, 1] / zz0
            x1, y1 = cx + f * V[i1, 0] / zz1, cy - f * V[i1, 1] / zz1
            x2, y2 = cx + f * V[i2, 0] / zz2, cy - f * V[i2, 1] / zz2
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
            iz = w0 / zz0 + w1 / zz1 + w2 / zz2
            depth = 1.0 / np.maximum(iz, 1e-6)
            sub = z[miny:maxy + 1, minx:maxx + 1]
            mm = m & (depth < sub)
            if not mm.any():
                continue
            sh = 1.0
            if shade:
                n = np.cross(V[i1] - V[i0], V[i2] - V[i0])
                ln = np.linalg.norm(n)
                if ln > 1e-12:
                    n = n / ln
                    sh = amb + sum(k * max(0.0, float(np.dot(n, L / np.linalg.norm(L))))
                                   for (L, k) in lights)
            if tex is not None and pr["UV"] is not None:
                us = [pr["UV"][i0, 0], pr["UV"][i1, 0], pr["UV"][i2, 0]]
                for k in (1, 2):
                    while us[k] - us[k - 1] > 0.5:
                        us[k] -= 1.0
                    while us[k] - us[k - 1] < -0.5:
                        us[k] += 1.0
                uu = w0 * us[0] + w1 * us[1] + w2 * us[2]
                vv = w0 * pr["UV"][i0, 1] + w1 * pr["UV"][i1, 1] + w2 * pr["UV"][i2, 1]
                tx = np.mod((uu * tW).astype(np.int32), tW)
                ty = np.clip((vv * tH).astype(np.int32), 0, tH - 1)
                tc = tex[ty, tx, :3] * sh
            else:
                tc = np.full((PY.shape[0], PY.shape[1], 3), sh, np.float32)
            img[miny:maxy + 1, minx:maxx + 1][mm] = tc[mm]
            z[miny:maxy + 1, minx:maxx + 1][mm] = depth[mm]
    return np.clip(img, 0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--glb", required=True)
    ap.add_argument("--shot", default="bust")
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", type=int, default=512)
    ap.add_argument("--yaw", type=float, default=18)
    ap.add_argument("--pitch", type=float, default=0)
    a = ap.parse_args()
    prims, tex = load_glb(a.glb)
    W = H = a.size
    # 50 mm on a 36 mm frame over 512 px = 512 * 50/36; a bust is that lens 0.9 m away
    f50 = W * 50.0 / 36.0
    shots = {
        "bust": dict(f=f50, dist=1.55, target=(0, 1.45, 0)),
        "face": dict(f=f50 * 1.6, dist=1.30, target=(0, 1.66, 0)),
        "full": dict(f=f50 * 0.55, dist=4.4, target=(0, 0.92, 0)),
        "wide": dict(f=f50 * 0.35, dist=6.5, target=(0, 0.95, 0)),
        "back": dict(f=f50, dist=1.55, target=(0, 1.45, 0)),
    }
    kw = dict(shots[a.shot])
    img = render(prims, tex, W, H, a.yaw, a.pitch, kw["f"], W / 2, H / 2,
                 target=kw["target"], dist=kw["dist"], ymin=-9, ymax=9)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    Image.fromarray((img * 255).astype(np.uint8)).save(a.out)
    print(a.out)


if __name__ == "__main__":
    main()
