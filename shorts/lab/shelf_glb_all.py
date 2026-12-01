#!/usr/bin/env python3
"""Add the .glb and the ok flag to every asset already on the shelf."""
import json
import sys
from pathlib import Path

sys.path.insert(0, "/workspace/shorts/scripts")
import shelf

rows = []
for meta in sorted(shelf.SHELF.glob("*/meta.json")):
    row = json.loads(meta.read_text())
    folder = meta.parent
    gltf = shelf.SHELF / row["gltf"]
    try:
        glb = shelf.to_glb(folder, gltf)
        row["glb"] = str(glb.relative_to(shelf.SHELF))
    except Exception as e:
        row["glb"] = ""
        print("no glb", row["id"], e)
    row["ok"] = bool(row.get("glb")) and shelf.valid(row.get("size_m"), row.get("triangles"))
    meta.write_text(json.dumps(row, indent=1))
    rows.append(row)
    print("%-26s ok=%-5s %-8s %s" % (row["id"], row["ok"],
                                     "x".join(str(v) for v in (row["size_m"] or [])),
                                     row.get("glb") or "-"))
(shelf.SHELF / "index.json").write_text(json.dumps(rows, indent=1))
ok = [r for r in rows if r["ok"]]
print("STEP ok shelf %d assets, %d usable" % (len(rows), len(ok)))
