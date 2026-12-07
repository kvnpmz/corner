"""uvbake.py - give a forma GLB world-scale UVs and faceted normals, so a 2.4 m stucco
texture covers 2.4 m of wall whatever the face's size.

Why this and not forma's `unwrap()`: unwrap packs each part's charts into [0,1] to fit one
image.  That is right for a character's atlas and wrong for a street, where a brick course has
to be 6.5 cm on a 30 m facade and on a 1 m wall alike.  So each triangle is projected onto its
dominant axis and its UVs are written in METRES; the material's `uv_transform` in raea then
scales by 1 / the texture's declared size (tex/manifest.json).

Triangles are split to unshared corners with the face's own normal.  That is not a shortcut: a
2004 wall is faceted, and a shared vertex cannot carry both a wall's normal and its floor's.

usage:
    python3 kit/uvbake.py GLB [GLB ...]          # rewrites in place, prints what it did
"""
import json
import struct
import sys

import numpy as np

# material name -> how its UVs are made.  "world" tiles in metres; "fit" maps the part's
# dominant plane across [0,1] (a card: a frond or a shrub is one image, not a tiling).
RULES = {
    "palm_frond": "fit", "shrub": "fit", "grass": "fit", "sky": "fit",
    "window_upper": "fit", "window_shop": "fit", "door": "fit", "signband": "fit",
}


def read_glb(path):
    raw = open(path, "rb").read()
    assert raw[:4] == b"glTF", path
    jlen, = struct.unpack("<I", raw[12:16])
    js = json.loads(raw[20:20 + jlen])
    off = 20 + jlen
    blen, btype = struct.unpack("<I4s", raw[off:off + 8])
    assert btype == b"BIN\x00"
    return js, raw[off + 8:off + 8 + blen]


CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16,
      5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def accessor(js, bin_, i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    dt = np.dtype(CT[a["componentType"]])
    n = NC[a["type"]]
    stride = bv.get("byteStride", 0)
    count = a["count"]
    if stride and stride != dt.itemsize * n:
        out = np.zeros((count, n), dt)
        for k in range(count):
            out[k] = np.frombuffer(bin_, dt, n, off + k * stride)
        return out
    return np.frombuffer(bin_, dt, count * n, off).reshape(count, n)


def node_matrix(nd):
    if "matrix" in nd:
        return np.array(nd["matrix"], np.float64).reshape(4, 4).T
    m = np.eye(4)
    t = np.array(nd.get("translation", [0, 0, 0]), np.float64)
    r = np.array(nd.get("rotation", [0, 0, 0, 1]), np.float64)   # x y z w
    s = np.array(nd.get("scale", [1, 1, 1]), np.float64)
    x, y, z, w = r
    R = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])
    m[:3, :3] = R * s
    m[:3, 3] = t
    return m


def world_uv(P, N, name):
    """Per-corner UVs.  P, N are (n,3).  Returns (n,2) in metres (or 0..1 for a card)."""
    if RULES.get(name) == "fit":
        # A card: ONE plane for the whole part.  The two axes come from the primitive's mean
        # normal, not from each triangle's, because a per-triangle choice projects the box's
        # six faces differently and shears the picture into triangles.
        n = np.abs(N.mean(axis=0))
        drop = int(np.argmax(n))
        a, b = [k for k in range(3) if k != drop]
        # the longer world span of the card runs along +u, so the image is upright on it
        span = P.max(0) - P.min(0)
        if span[a] < span[b]:
            a, b = b, a
        u = (P[:, a] - P[:, a].min()) / max(1e-6, span[a])
        v = (P[:, b] - P[:, b].min()) / max(1e-6, span[b])
        return np.stack([u, v], 1)
    ax = np.argmax(np.abs(N), axis=1)                  # 0 = x, 1 = y, 2 = z
    u = np.zeros(len(P))
    v = np.zeros(len(P))
    u[ax == 0], v[ax == 0] = P[ax == 0, 1], P[ax == 0, 2]
    u[ax == 1], v[ax == 1] = P[ax == 1, 0], P[ax == 1, 2]
    u[ax == 2], v[ax == 2] = P[ax == 2, 0], P[ax == 2, 1]
    return np.stack([u, v], 1)


def bake(path):
    js, bin_ = read_glb(path)
    mats = js.get("materials", [])
    buf, views, accs = [], [], []
    meshes, nodes = [], []

    def add(arr, ctype, typ, minmax=False):
        b = np.ascontiguousarray(arr).tobytes()
        pad = (-len(b)) % 4
        off = sum(len(x) for x in buf)
        buf.append(b + b"\x00" * pad)
        views.append({"buffer": 0, "byteOffset": off, "byteLength": len(b)})
        acc = {"bufferView": len(views) - 1, "componentType": ctype,
               "count": int(len(arr) if arr.ndim == 1 else arr.shape[0]), "type": typ}
        if minmax:
            a = np.asarray(arr, np.float64)
            acc["min"] = [float(x) for x in a.min(axis=0)]
            acc["max"] = [float(x) for x in a.max(axis=0)]
        accs.append(acc)
        return len(accs) - 1

    def walk(ni, parent):
        nd = js["nodes"][ni]
        M = parent @ node_matrix(nd)
        if "mesh" in nd:
            for pi, prim in enumerate(js["meshes"][nd["mesh"]]["primitives"]):
                P = accessor(js, bin_, prim["attributes"]["POSITION"]).astype(np.float64)
                idx = (accessor(js, bin_, prim["indices"]).ravel().astype(np.int64)
                       if "indices" in prim else np.arange(len(P)))
                P = (M @ np.c_[P, np.ones(len(P))].T).T[:, :3]
                mi = prim.get("material", 0)
                name = mats[mi].get("name", "mat%d" % mi) if mats else "mat"
                F = idx.reshape(-1, 3)
                Q = P[F].reshape(-1, 3)
                tri = Q.reshape(-1, 3, 3)
                nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
                ln = np.linalg.norm(nrm, axis=1)
                ln[ln < 1e-12] = 1
                nrm = nrm / ln[:, None]
                Nc = np.repeat(nrm, 3, axis=0)
                uv = world_uv(Q, Nc, name)
                acc_p = add(Q.astype(np.float32), 5126, "VEC3", minmax=True)
                acc_n = add(Nc.astype(np.float32), 5126, "VEC3")
                acc_u = add(uv.astype(np.float32), 5126, "VEC2")
                acc_i = add(np.arange(len(Q), dtype=np.uint32), 5125, "SCALAR")
                meshes.append({"name": nd.get("name", "part") + ("_%d" % pi if pi else ""),
                               "primitives": [{
                                   "attributes": {"POSITION": acc_p, "NORMAL": acc_n,
                                                  "TEXCOORD_0": acc_u},
                                   "indices": acc_i, "material": mi, "mode": 4}]})
                nodes.append({"name": meshes[-1]["name"], "mesh": len(meshes) - 1})
        for ch in nd.get("children", []):
            walk(ch, M)

    scene = js["scenes"][js.get("scene", 0)]
    for ni in scene["nodes"]:
        walk(ni, np.eye(4))

    blob = b"".join(buf)
    new = {"asset": {"version": "2.0", "generator": "uvbake (world-scale UVs)"},
           "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
           "nodes": nodes, "meshes": meshes, "materials": mats,
           "accessors": accs, "bufferViews": views,
           "buffers": [{"byteLength": len(blob)}]}
    jb = json.dumps(new, separators=(",", ":")).encode()
    jb += b" " * ((-len(jb)) % 4)
    total = 12 + 8 + len(jb) + 8 + len(blob)
    glb = (b"glTF" + struct.pack("<II", 2, total)
           + struct.pack("<I", len(jb)) + b"JSON" + jb
           + struct.pack("<I", len(blob)) + b"BIN\x00" + blob)
    open(path, "wb").write(glb)
    return len(meshes), total


if __name__ == "__main__":
    for p in sys.argv[1:]:
        nm, size = bake(p)
        print("%s: %d meshes, world-scale UVs, %.1f KB" % (p, nm, size / 1024))
