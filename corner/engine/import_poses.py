"""Blender independent GLB reader, including the Y-up conversion and bounding boxes.

Arguments after the folder pick rows of its source.json. Without them every row is read.
"""

from pathlib import Path
import os, re
import bpy, json, hashlib, sys
import numpy as np

folder, *numbers = sys.argv[sys.argv.index("--") + 1:]
folder = Path(folder)
slot=os.environ["CORNER_SLOT"]
if not re.fullmatch(r"episodes/part[1-9][0-9]*",slot) or not __debug__ or folder.resolve().parent != (Path.cwd() / slot / Path("checks")).resolve():
    raise ValueError("check Blender assertions and output directory")
rows, checks = json.loads((folder / "source.json").read_text()), []
for row in [rows[int(i)] for i in numbers] or rows:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = folder / row["name"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"]
    assert "FINISHED" in bpy.ops.import_scene.gltf(filepath=str(path))
    (obj,) = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    mesh = obj.data
    mesh.calc_loop_triangles()
    count = len(mesh.loop_triangles)
    assert count == row["triangles"] and count > 0
    points = np.array([tuple(obj.matrix_world @ v.co) for v in mesh.vertices])[:, [0, 2, 1]] * [1, 1, -1]
    bounds = [points.min(0), points.max(0)]
    assert np.isfinite(points).all() and np.allclose(bounds, row["bounds"], atol=1.0e-6)
    assert all(p.area > 0 for p in mesh.polygons)
    checks.append(dict(name=path.name, triangles=count, sha256=row["sha256"], boundsOK=True))
(folder / "blender.json").write_text(
    json.dumps(dict(version=bpy.app.version_string, checks=checks), indent=2) + "\n"
)
print("PASS Blender", bpy.app.version_string, [(c["name"], c["triangles"]) for c in checks])
