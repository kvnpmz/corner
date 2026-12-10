"""unlit.py - mark glb materials KHR_materials_unlit, so the renderer shows their (baked, painted)
texture as-is instead of re-lighting it. usage: python3 kit/unlit.py file.glb [material_index ...] [gN ...]   (gN: give mesh N its own unlit material)"""
import json, struct, sys
path = sys.argv[1]
idx = [int(a) for a in sys.argv[2:] if not a.startswith("g")]
geo = [int(a[1:]) for a in sys.argv[2:] if a.startswith("g")]
b = open(path, "rb").read()
jl = struct.unpack_from("<I", b, 12)[0]
js = json.loads(b[20:20 + jl]); rest = b[20 + jl:]
for i in idx:
    js["materials"][i].setdefault("extensions", {})["KHR_materials_unlit"] = {}
for g in geo:
    js.setdefault("materials", []).append({"pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": 1},
                                          "extensions": {"KHR_materials_unlit": {}}})
    for prim in js["meshes"][g]["primitives"]:
        prim["material"] = len(js["materials"]) - 1
js["extensionsUsed"] = sorted(set(js.get("extensionsUsed", []) + ["KHR_materials_unlit"]))
j = json.dumps(js, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(j) + len(rest)) + struct.pack("<II", len(j), 0x4E4F534A) + j + rest
open(path, "wb").write(out); print("unlit: materials", idx, "meshes", geo)
