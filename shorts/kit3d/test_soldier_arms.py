"""t54 regression: the base mannequin's arms/hands must be gone from soldier.glb.

The armour supplies the limbs. The GLB keeps the same origin (no node transform)
and the same 1.78775 m height, but no vertex may sit outside the armour/rifle
envelope (|x| <= 0.36). The old GLB failed this at |x| = 0.5247 (base hands).

Run: python3 shorts/kit3d/test_soldier_arms.py
"""
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GLB = os.path.join(HERE, "out", "soldier.glb")
HEIGHT = 1.78775
ARMOUR_X = 0.36


def load_glb(path):
    data = open(path, "rb").read()
    length = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + length])
    base = 20 + length + 8
    positions = []
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            acc = prim["attributes"]["POSITION"]
            a = doc["accessors"][acc]
            bv = doc["bufferViews"][a["bufferView"]]
            start = base + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
            positions.append(np.frombuffer(data, dtype="<f4", count=a["count"] * 3,
                                           offset=start).reshape(-1, 3))
    return doc, np.vstack(positions)


def main() -> int:
    doc, v = load_glb(GLB)
    node = doc["nodes"][0]
    assert not ({"translation", "rotation", "scale"} & set(node)), "origin moved"
    assert abs(v[:, 1].min()) < 1e-5, "feet no longer on z=0"
    assert abs(v[:, 1].max() - HEIGHT) < 1e-4, "height changed"
    worst = float(np.abs(v[:, 0]).max())
    assert worst <= ARMOUR_X, f"base arm/hand geometry still present: |x|={worst:.4f}"
    print(f"ok soldier arms removed: |x|max={worst:.4f}, height={HEIGHT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
