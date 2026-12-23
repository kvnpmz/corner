"""Episode 1's dense city from library/set.glb and library/tex/, re-lit for blue hour.

The shared set is only read. Its facades are cropped, moved into the stakeout street's
coordinates and packed per material; the street's own ground is built in stakeout.py.
"""
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image
from kit import glb

ROOT = Path(__file__).resolve().parents[2]
SET = "library/set.glb"
TEX = "library/tex"
# Shader tags (scene.glsl): -41 walls, -42 dark glazing, -43 shopfronts, -44 awnings and signs,
# -45 stone trim, -47 metal; lit windows are -40.
TAGS = {"stucco_warm": -41, "stucco_green": -41, "stucco_pink": -41, "stucco_lit": -41, "brick": -41,
        "clapboard": -41, "window_upper": -42, "window_shop": -43, "door": -43, "awning": -44,
        "signband": -44, "pavement": -45, "kerb": -45, "metal": -47, "car_paint": -47}
GROUND = {"asphalt", "roadline"}


def inputs():
    return [SET, "kit/glb.py", f"{TEX}/manifest.json"] + [f"{TEX}/{n}.png" for n in sorted(TAGS)] + \
        [f"{TEX}/asphalt.png"]


@lru_cache(maxsize=1)
def parts():
    """Every primitive of the set as (material, node index, positions, normals, uv, triangles)."""
    doc, blob = glb.read(ROOT / SET)
    mats = [m["name"] for m in doc["materials"]]
    out = []
    for i, node in enumerate(doc["nodes"]):
        if "mesh" not in node:
            continue
        t = np.array(node.get("translation", [0, 0, 0]), float)
        for prim in doc["meshes"][node["mesh"]]["primitives"]:
            name = mats[prim["material"]]
            if name not in TAGS:
                continue
            a = prim["attributes"]
            p = glb.accessor(doc, blob, a["POSITION"]).astype(float) + t
            n = glb.accessor(doc, blob, a["NORMAL"]).astype(float)
            uv = glb.accessor(doc, blob, a["TEXCOORD_0"]).astype(float)
            idx = glb.accessor(doc, blob, prim["indices"]).astype(np.int64).reshape(-1, 3)
            out.append((name, i, p, n, uv, idx))
    return out


def textures(scope):
    for name in sorted(set(TAGS) | {"asphalt"}):
        image = np.asarray(Image.open(ROOT / TEX / f"{name}.png").convert("RGB"))
        scope.plain("city_" + name, image)


def block(lo, hi, offset, *, cut=(), holes=(), removed=None, lit=0.3, shops=0.25, seed=25):
    """The set inside the box lo..hi (set coordinates) moved by offset into street space.

    cut lists street-space boxes (lo, hi) whose triangles are left out by their centres, such as
    a shopfront that a scene replaces. Every triangle touching a box in holes is left out too, and
    the large ones are appended to removed, in street space, for the scene to rebuild with the
    openings. A share `lit` of upper windows and `shops` of shop windows glow (tag -40).
    """
    lo, hi, offset = map(np.asarray, (lo, hi, offset))
    batches = {}
    for name, node, p, n, uv, idx in parts():
        tri = p[idx]
        centre = tri.mean(1)
        keep = np.all((centre >= lo) & (centre <= hi), axis=1)
        if name in ("pavement", "kerb"):
            keep &= tri[:, :, 1].max(1) > 0.3
        for a, b in cut:
            inside = np.all((centre + offset >= a) & (centre + offset <= b), axis=1)
            keep &= ~inside
        for a, b in holes:
            touch = np.all((tri.min(1) + offset < b) & (tri.max(1) + offset > a), axis=1) & keep
            if removed is not None:
                area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
                removed.extend((name, t + offset) for t in tri[touch & (area > 1.0)])
            keep &= ~touch
        if not keep.any():
            continue
        idx = idx[keep]
        v = np.empty((len(idx), 3, 12), np.float32)
        v[:, :, :3] = p[idx] + offset
        v[:, :, 3:6] = n[idx]
        v[:, :, 6:8] = uv[idx] * [1, -1] + [0, 1]
        v[:, :, 8:11] = 1.0
        tag = TAGS[name]
        draw = np.random.default_rng(seed * 7919 + node).random()
        if name == "window_upper" and draw < lit:
            tag = -40
        if name == "window_shop" and draw < shops:
            tag = -40
        v[:, :, 11] = tag
        batches.setdefault("city_" + name, []).append(v.reshape(-1, 12))
    return {k: np.concatenate(v) for k, v in batches.items()}
