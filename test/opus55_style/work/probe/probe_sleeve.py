import bpy, bmesh, math, sys
import numpy as np
sys.path.insert(0, "/workspace/test/opus55_style/work")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/films/ps2/corner/media/cast_sh2/marv.glb")
sh = bpy.data.objects["hero_5"]
bm = bmesh.new(); bm.from_mesh(sh.data); bm.transform(sh.matrix_world)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
# walk boundary loops
bedges = [e for e in bm.edges if e.is_boundary]
adj = {}
for e in bedges:
    a, b = e.verts
    adj.setdefault(a.index, []).append(b.index)
    adj.setdefault(b.index, []).append(a.index)
seen = set(); loops = []
for s in adj:
    if s in seen: continue
    loop = [s]; seen.add(s); prev = None; cur = s
    while True:
        nxt = [n for n in adj[cur] if n != prev and n not in seen]
        if not nxt: break
        prev, cur = cur, nxt[0]; seen.add(cur); loop.append(cur)
    loops.append(loop)
bm.verts.ensure_lookup_table()
for L in loops:
    P = np.array([bm.verts[i].co[:] for i in L])
    print("loop n=%d  x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f" % (len(L), P[:,0].min(), P[:,0].max(), P[:,1].min(), P[:,1].max(), P[:,2].min(), P[:,2].max()))
    if P[:,0].mean() < -0.1 and P[:,2].mean() > 0.3:
        c = P.mean(0); _, sv, vt = np.linalg.svd(P - c); n = vt[2]
        if n[2] < 0: n = -n
        d = (P - c) @ n
        print("   left sleeve: normal", np.round(n, 3), "sv", np.round(sv, 3))
        print("   d along loop:", np.round(d * 100, 1).tolist())
