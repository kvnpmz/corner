"""Inspect pilot.glb / commuter.glb: skins, joints, weights, colours, bounds."""
import sys, json
import numpy as np

def glb_json(path):
    import struct
    with open(path, "rb") as f:
        data = f.read()
    assert data[:4] == b"glTF"
    glen = struct.unpack("<I", data[12:16])[0]
    return json.loads(data[20:20 + glen])

for path in sys.argv[1:]:
    print("=" * 70)
    print(path)
    j = glb_json(path)
    print("meshes:", len(j.get("meshes", [])), "nodes:", len(j.get("nodes", [])),
          "skins:", len(j.get("skins", [])), "images:", len(j.get("images", [])),
          "materials:", len(j.get("materials", [])), "animations:", len(j.get("animations", [])))
    for mi, m in enumerate(j.get("meshes", [])):
        for p in m["primitives"]:
            print(f"  mesh {mi} prim: attrs={sorted(p['attributes'].keys())} mode={p.get('mode', 4)}",
                  "mat=", p.get("material"))
    for si, s in enumerate(j.get("skins", [])):
        print(f"  skin {si}: joints={len(s['joints'])} skeleton={s.get('skeleton')}")
        print("   joints:", [j["nodes"][n].get("name", n) for n in s["joints"]])
        ibm = s.get("inverseBindMatrices")
        if ibm is not None:
            acc = j["accessors"][ibm]
            print("   ibm acc:", acc["count"], acc["type"])
    for ni, n in enumerate(j.get("nodes", [])):
        if "skin" in n or "mesh" in n:
            print(f"  node {ni}: name={n.get('name')} mesh={n.get('mesh')} skin={n.get('skin')}",
                  "children=", len(n.get("children", [])))
    # extras / proportions
    root = j.get("nodes", [])
    for n in root:
        if "extras" in n:
            print("  node extras:", n.get("name"), json.dumps(n["extras"])[:400])
    print("  asset extras:", json.dumps(j.get("asset", {}).get("extras", {}))[:600])
