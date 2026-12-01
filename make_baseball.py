#!/usr/bin/env python3
"""Build a stylized baseball glTF (white sphere + red seams) into assets/baseball_01."""
import json, struct, math, pathlib
import numpy as np

OUT = pathlib.Path("/workspace/assets/baseball_01")
OUT.mkdir(parents=True, exist_ok=True)
ID = "baseball_01"

WS, HS = 64, 48
R = 1.0
n1 = np.array([0.0, 0.70, 0.714]); n1 /= np.linalg.norm(n1)
n2 = np.array([0.0, 0.70, -0.714]); n2 /= np.linalg.norm(n2)
W = 0.055

pos, nrm, col, idx = [], [], [], []
for iy in range(HS + 1):
    v = iy / HS
    phi = v * math.pi
    for ix in range(WS + 1):
        u = ix / WS
        th = u * 2 * math.pi
        x = math.sin(phi) * math.cos(th)
        y = math.cos(phi)
        z = math.sin(phi) * math.sin(th)
        p = np.array([x, y, z])
        pos.append([x * R, y * R, z * R])
        nrm.append([x, y, z])
        d = min(abs(float(p @ n1)), abs(float(p @ n2)))
        if d < W:
            t = d / W
            col.append([0.72 + 0.1 * t, 0.10, 0.10, 1.0])
        else:
            col.append([0.96, 0.95, 0.92, 1.0])

for iy in range(HS):
    for ix in range(WS):
        a = iy * (WS + 1) + ix
        b = a + 1
        c = a + (WS + 1)
        d = c + 1
        idx += [a, c, b, b, c, d]

pos = np.array(pos, dtype=np.float32)
nrm = np.array(nrm, dtype=np.float32)
col = np.array(col, dtype=np.float32)
idx = np.array(idx, dtype=np.uint32)

buf = pos.tobytes() + nrm.tobytes() + col.tobytes() + idx.tobytes()
(OUT / (ID + ".bin")).write_bytes(buf)
oP, oN, oC, oI = 0, pos.nbytes, pos.nbytes + nrm.nbytes, pos.nbytes + nrm.nbytes + col.nbytes

def acc(off, count, typ, comp, mn=None, mx=None):
    a = {"bufferView": len(bv), "componentType": comp, "count": count, "type": typ}
    if mn is not None: a["min"] = mn; a["max"] = mx
    return a

bv = [
    {"buffer": 0, "byteOffset": oP, "byteLength": pos.nbytes, "target": 34962},
    {"buffer": 0, "byteOffset": oN, "byteLength": nrm.nbytes, "target": 34962},
    {"buffer": 0, "byteOffset": oC, "byteLength": col.nbytes, "target": 34962},
    {"buffer": 0, "byteOffset": oI, "byteLength": idx.nbytes, "target": 34963},
]
gltf = {
    "asset": {"version": "2.0", "generator": "make_baseball"},
    "scene": 0,
    "scenes": [{"nodes": [0]}],
    "nodes": [{"mesh": 0, "name": ID}],
    "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2},
                                 "indices": 3, "material": 0}]}],
    "materials": [{"name": "ball", "pbrMetallicRoughness": {
        "baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0.0, "roughnessFactor": 0.45}}],
    "accessors": [
        {"bufferView": 0, "componentType": 5126, "count": len(pos), "type": "VEC3",
         "min": pos.min(axis=0).tolist(), "max": pos.max(axis=0).tolist()},
        {"bufferView": 1, "componentType": 5126, "count": len(nrm), "type": "VEC3"},
        {"bufferView": 2, "componentType": 5126, "count": len(col), "type": "VEC4"},
        {"bufferView": 3, "componentType": 5125, "count": len(idx), "type": "SCALAR"},
    ],
    "bufferViews": bv,
    "buffers": [{"byteLength": len(buf), "uri": ID + ".bin"}],
}
(OUT / (ID + ".gltf")).write_text(json.dumps(gltf, indent=1))
print("wrote", OUT, "verts", len(pos), "tris", len(idx)//3, "bytes", len(buf))