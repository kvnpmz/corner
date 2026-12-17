"""Decimate the detailed rest-pose parts into the display meshes (inside Blender).

  src/bl src/ar_decimate.py -- [factor=8]

Reads build/ar/char/rest.npz (parts, per-vertex weights, per-face component ids and per-component
triangle budgets), decimates each component with Blender's quadric collapse (detail kept where
the weight is high), and writes
build/ar/char/lo_rest.npz: per part the display positions, triangles and per-corner UVs.
UVs are interpolated by the decimator, so the display meshes keep the detailed meshes' layouts.
"""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bl_util as U  # noqa: E402

CHAR = U.ROOT / "build/ar/char"


def decimate(ob, target, weights=None, factor=8.0, invert=False):
    me = ob.data
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    if not target or target >= tris:
        return
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    mod = ob.modifiers.new("dec", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.use_collapse_triangulate = True
    if weights is not None:
        vg = ob.vertex_groups.new(name="w")
        for i, w in enumerate(weights):
            vg.add([i], float(w), "REPLACE")
        mod.vertex_group = "w"
        mod.vertex_group_factor = factor
        mod.invert_vertex_group = invert
    # The ratio is in faces of the (quad) input; bisect until the triangle count lands.
    lo, hi = 0.0, 1.0
    best = (1e9, 1.0)
    for _ in range(24):
        mod.ratio = (lo + hi) / 2
        dg = bpy.context.evaluated_depsgraph_get()
        n = sum(len(p.vertices) - 2 for p in ob.evaluated_get(dg).data.polygons)
        if n <= target * 1.01 and abs(n - target) < best[0]:
            best = (abs(n - target), mod.ratio)
        if n > target:
            hi = mod.ratio
        else:
            lo = mod.ratio
        if abs(n - target) < target * 0.005:
            break
    mod.ratio = best[1]
    bpy.ops.object.modifier_apply(modifier=mod.name)
    ob.select_set(False)


def export(ob):
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    pos = np.array([v.co[:] for v in me.vertices], np.float32)
    uvl = me.uv_layers["UVMap"].data
    faces, uv = [], []
    for p in me.polygons:
        faces.append(list(p.vertices))
        uv.append([uvl[i].uv[:] for i in p.loop_indices])
    return pos, np.array(faces, np.int32), np.array(uv, np.float32)


def main():
    args = dict(a.split("=") for a in sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else {}
    factor = float(args.get("factor", 8))
    U.reset()
    d = np.load(CHAR / "rest.npz")
    out = {}
    total = 0
    for part in ("body", "cloth", "eyes", "knit"):
        pos, faces, uv = d[f"{part}_hi.pos"], d[f"{part}_hi.faces"], d[f"{part}_hi.uv"]
        comp, targets = d[f"{part}.comp"], d[f"{part}.targets"]
        w = d[f"{part}.weight"] if f"{part}.weight" in d.files else None
        P, F, UV = [], [], []
        base = 0
        for c in np.unique(comp):
            if c < 0:
                continue
            m = comp == c
            used = np.unique(faces[m])
            remap = -np.ones(len(pos), int)
            remap[used] = np.arange(len(used))
            ob = U.mesh_from_part(f"{part}_{c}", pos[used], remap[faces[m]], uv[m], smooth=False)
            target = int(targets[c]) if targets[c] > 0 else None
            # Blender adds cost where the group weight is low, so pass 1 - weight (invert).
            # Zero (inverted) weight locks a vertex in Blender, so cap the detail weight below 1.
            decimate(ob, target, None if w is None else np.minimum(w[used], 0.85), factor, invert=True)
            p, f, u = export(ob)
            P.append(p)
            F.append(f + base)
            UV.append(u)
            base += len(p)
            print("decimated", part, c, len(f), "triangles", flush=True)
        out[f"{part}.pos"] = np.concatenate(P)
        out[f"{part}.faces"] = np.concatenate(F).astype(np.int32)
        out[f"{part}.uv"] = np.concatenate(UV)
        total += sum(len(f) for f in F)
    np.savez_compressed(CHAR / "lo_rest.npz", **out)
    print("total", total)


if __name__ == "__main__":
    main()
