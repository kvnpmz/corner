"""glb.py - a small, honest glTF 2.0 binary writer and reader.

Written rather than borrowed because the cast needs things the available readers do not keep:
per-material primitives sharing one skin, two-bone skin weights, and animation channels whose
times are the same on every rebuild (NFR-1).  It reads and writes only what this project uses,
and says so, rather than pretending to be general.
"""
import json
import struct

import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16,
      5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
NCT = {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4", 16: "MAT4"}

class Writer:
    def __init__(self):
        self.js = {"asset": {"version": "2.0", "generator": "gta-sa-corner/kit/glb.py"},
                   "scenes": [{"nodes": []}], "scene": 0,
                   "nodes": [], "meshes": [], "materials": [], "accessors": [],
                   "bufferViews": [], "buffers": [], "skins": [], "animations": [],
                   "samplers": [], "images": [], "textures": []}
        self.bin = []

    def _acc(self, arr, ctype, typ, minmax=False, target=None):
        arr = np.ascontiguousarray(arr)
        b = arr.tobytes()
        pad = (-len(b)) % 4
        off = sum(len(x) for x in self.bin)
        self.bin.append(b + b"\x00" * pad)
        bv = {"buffer": 0, "byteOffset": off, "byteLength": len(b)}
        if target:
            bv["target"] = target
        self.js["bufferViews"].append(bv)
        a = {"bufferView": len(self.js["bufferViews"]) - 1, "componentType": ctype,
             "count": int(arr.shape[0]), "type": typ}
        if minmax:
            flat = np.asarray(arr).reshape(len(arr), -1)
            a["min"] = [float(x) for x in flat.min(axis=0)]
            a["max"] = [float(x) for x in flat.max(axis=0)]
        self.js["accessors"].append(a)
        return len(self.js["accessors"]) - 1

    def add_texture(self, png_bytes, name):
        off = sum(len(x) for x in self.bin)
        pad = (-len(png_bytes)) % 4
        self.bin.append(png_bytes + b"\x00" * pad)
        self.js["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": len(png_bytes)})
        self.js["images"].append({"bufferView": len(self.js["bufferViews"]) - 1,
                                  "mimeType": "image/png", "name": name})
        self.js["samplers"].append({"magFilter": 9728, "minFilter": 9728,
                                    "wrapS": 10497, "wrapT": 10497})
        self.js["textures"].append({"source": len(self.js["images"]) - 1,
                                    "sampler": len(self.js["samplers"]) - 1})
        return len(self.js["textures"]) - 1

    def material(self, name, rgba, tex=None):
        m = {"name": name, "doubleSided": True,
             "pbrMetallicRoughness": {"baseColorFactor": list(rgba),
                                      "metallicFactor": 0.0, "roughnessFactor": 1.0}}
        if tex is not None:
            m["pbrMetallicRoughness"]["baseColorTexture"] = {"index": tex}
        self.js["materials"].append(m)
        return len(self.js["materials"]) - 1

    def mesh(self, name, prims):
        """prims: list of dict(P, N, UV, IDX, MAT, C?)"""
        out = []
        for p in prims:
            attrs = {
                "POSITION": self._acc(p["P"].astype(np.float32), 5126, "VEC3", minmax=True, target=34962),
                "NORMAL": self._acc(p["N"].astype(np.float32), 5126, "VEC3", target=34962),
            }
            if "UV" in p:
                attrs["TEXCOORD_0"] = self._acc(p["UV"].astype(np.float32), 5126, "VEC2", target=34962)
            if "J" in p:
                attrs["JOINTS_0"] = self._acc(p["J"].astype(np.uint8), 5121, "VEC4", target=34962)
                attrs["WEIGHTS_0"] = self._acc(p["W"].astype(np.float32), 5126, "VEC4", target=34962)
            if "C" in p:
                attrs["COLOR_0"] = self._acc(p["C"].astype(np.float32), 5126, "VEC4", target=34962)
            idx = self._acc(p["IDX"].astype(np.uint32).ravel(), 5125, "SCALAR", target=34963)
            prim = {"attributes": attrs, "indices": idx, "material": p["MAT"], "mode": 4}
            out.append(prim)
        self.js["meshes"].append({"name": name, "primitives": out})
        return len(self.js["meshes"]) - 1

    def save(self, path):
        blob = b"".join(self.bin)
        self.js["buffers"] = [{"byteLength": len(blob)}]
        jb = json.dumps(self.js, separators=(",", ":")).encode()
        jb += b" " * ((-len(jb)) % 4)
        total = 12 + 8 + len(jb) + 8 + len(blob)
        open(path, "wb").write(
            b"glTF" + struct.pack("<II", 2, total)
            + struct.pack("<I", len(jb)) + b"JSON" + jb
            + struct.pack("<I", len(blob)) + b"BIN\x00" + blob)
        return total

def read(path):
    with open(path, "rb") as stream:
        raw = stream.read()
    assert raw[:4] == b"glTF"
    jlen, = struct.unpack("<I", raw[12:16])
    js = json.loads(raw[20:20 + jlen])
    off = 20 + jlen
    blen, = struct.unpack("<I", raw[off:off + 4])
    return js, raw[off + 8:off + 8 + blen]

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
