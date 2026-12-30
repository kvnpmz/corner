"""glbmesh.py - read a delivered .glb back as welded triangles, grouped like the film groups it.

The three coupé instruments (kit/car_audit.py, kit/coupe_landmarks.py, ../archive/corner/early/kit/_coupe.py) all need
the same thing: the triangles of a built .glb, in glTF's Y-up space, each one attributed to the
mesh name it came from and the material it was drawn with.  Doing that by hand in three places
is how two instruments end up disagreeing about what "the car" is.

Separate on purpose from kit/glb.py (the writer the cast uses): this file only reads, and it
never raises on a commercial exporter's extras - it walks nodes, multiplies the parent chain's
matrices and reads whatever accessors are present.
"""
import json
import os
import struct

import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16,
      5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def read(path):
    raw = open(path, "rb").read()
    if raw[:4] != b"glTF":
        raise SystemExit("%s is not a .glb" % path)
    jlen, = struct.unpack("<I", raw[12:16])
    js = json.loads(raw[20:20 + jlen])
    off = 20 + jlen
    blen, = struct.unpack("<I", raw[off:off + 4])
    blob = raw[off + 8:off + 8 + blen]
    return js, blob


def acc(js, blob, i):
    a = js["accessors"][i]
    bv = js["bufferViews"][a["bufferView"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    dt = np.dtype(CT[a["componentType"]])
    n = NC[a["type"]]
    count = a["count"]
    stride = bv.get("byteStride", 0)
    if stride and stride != dt.itemsize * n:
        out = np.zeros((count, n), dt)
        for k in range(count):
            out[k] = np.frombuffer(blob, dt, n, off + k * stride)
        return out
    return np.frombuffer(blob, dt, count * n, off).reshape(count, n)


def node_mats(js):
    """world matrix per node, walked from the scene roots."""
    def local(nd):
        if "matrix" in nd:
            return np.array(nd["matrix"], np.float64).reshape(4, 4).T
        M = np.eye(4)
        t = nd.get("translation", [0, 0, 0])
        r = nd.get("rotation", [0, 0, 0, 1])
        s = nd.get("scale", [1, 1, 1])
        x, y, z, w = r
        R = np.array([
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ])
        M[:3, :3] = R @ np.diag(s)
        M[:3, 3] = t
        return M

    mats = {}
    scene = js.get("scenes", [{}])[js.get("scene", 0)]
    stack = [(ni, np.eye(4)) for ni in scene.get("nodes", [])]
    while stack:
        ni, P = stack.pop()
        nd = js["nodes"][ni]
        M = P @ local(nd)
        mats[ni] = M
        for c in nd.get("children", []):
            stack.append((c, M))
    return mats


def triangles(path):
    """-> list of dict(name, material, V (n,3,3) world Y-up), one per (node, primitive)."""
    js, blob = read(path)
    mats = node_mats(js)
    mats_by_mesh = {}
    for ni, M in mats.items():
        mi = js["nodes"][ni].get("mesh")
        if mi is not None:
            mats_by_mesh.setdefault(mi, []).append(M)
    matnames = [m.get("name", "mat%d" % i) for i, m in enumerate(js.get("materials", []))]
    mesh_nodes = {}
    for ni, nd in enumerate(js["nodes"]):
        if "mesh" in nd:
            mesh_nodes.setdefault(nd["mesh"], []).append(ni)
    out = []
    for mi, mesh in enumerate(js.get("meshes", [])):
        nodes = mesh_nodes.get(mi, [])
        for p in mesh.get("primitives", []):
            if p.get("mode", 4) != 4:
                continue
            P = acc(js, blob, p["attributes"]["POSITION"]).astype(np.float64)
            idx = acc(js, blob, p["indices"]).reshape(-1).astype(np.int64) \
                if "indices" in p else np.arange(len(P))
            if len(idx) % 3:
                idx = idx[:len(idx) - len(idx) % 3]
            uv = acc(js, blob, p["attributes"]["TEXCOORD_0"]) if "TEXCOORD_0" in p["attributes"] else None
            mat = matnames[p["material"]] if "material" in p else ""
            for ni in nodes:
                nd = js["nodes"][ni]
                M = mats[ni]
                Vh = np.concatenate([P, np.ones((len(P), 1))], axis=1) @ M.T
                V = Vh[:, :3]
                out.append(dict(name=nd.get("name") or "node%d" % ni,
                                material=mat, V=V, I=idx.reshape(-1, 3), UV=uv))
    return out


def part_triangles(path, name=None):
    """all triangles welded into one array, optionally only those whose node name contains name."""
    tris = []
    for t in triangles(path):
        if name and name not in t["name"]:
            continue
        tris.append(t["V"][t["I"]])
    if not tris:
        return np.zeros((0, 3, 3))
    return np.concatenate(tris, axis=0)


def bbox(T):
    if len(T) == 0:
        return None
    P = T.reshape(-1, 3)
    return tuple(P.min(axis=0)), tuple(P.max(axis=0))


def exact_point_ids(P, tol=1e-5):
    """Collision-free welding ids: identical quantised corners share an id.

    np.unique(axis=0) is a lexicographic sort, not a hash, so it cannot collide.
    """
    _, inv = np.unique(np.round(P / tol).astype(np.int64), axis=0, return_inverse=True)
    return inv.reshape(-1)


def unique_edges(T):
    """edge -> number of triangles that have it, keyed on the welding quantum 1e-5 m."""
    ids = exact_point_ids(T.reshape(-1, 3))
    e = np.stack([ids.reshape(-1, 3)[:, [0, 1]], ids.reshape(-1, 3)[:, [1, 2]],
                  ids.reshape(-1, 3)[:, [2, 0]]], axis=1).reshape(-1, 2)
    e = np.sort(e, axis=1)
    U, C = np.unique(e, axis=0, return_counts=True)
    return U, C


if __name__ == "__main__":
    import sys
    for p in sys.argv[1:]:
        T = part_triangles(p)
        lo, hi = bbox(T)
        print("%s  tris %d  bbox %s..%s  size %s"
              % (os.path.basename(p), len(T), np.round(lo, 3), np.round(hi, 3),
                 np.round(np.subtract(hi, lo), 3)))
