import bpy, sys, bmesh
sys.path.insert(0, "/root/.agentcraft/goose/worktrees/workspace/wren-t54/shorts/kit3d")
import soldier, common

common.reset()
bpy.ops.wm.obj_import(filepath=soldier.BASE_OBJ)
obj = bpy.context.object
obj.rotation_euler = (soldier.math.radians(-90.0), 0.0, 0.0)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
s = 0.1055
obj.scale = (s, s, s)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
low = min((obj.matrix_world @ v.co).z for v in obj.data.vertices)
obj.location = (0, 0, -low)
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

# component pass
verts = obj.data.vertices
adj = [[] for _ in range(len(verts))]
for e in obj.data.edges:
    a, b = e.vertices; adj[a].append(b); adj[b].append(a)
outside = {i for i, v in enumerate(verts) if abs(v.co.x) > 0.17}
seen = set(); doomed = []
for start in sorted(outside):
    if start in seen: continue
    comp=[start]; seen.add(start); stack=[start]
    while stack:
        i=stack.pop()
        for j in adj[i]:
            if j in outside and j not in seen:
                seen.add(j); stack.append(j); comp.append(j)
    if any(abs(verts[i].co.x) > 0.30 for i in comp):
        doomed.extend(comp)
print("component-deleted", len(doomed))
bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in doomed], context="VERTS")
bm.to_mesh(obj.data); bm.free()

import collections
rows = collections.Counter(); mx = {}
for v in obj.data.vertices:
    if abs(v.co.x) > 0.17:
        zb = int(v.co.z*10)/10
        rows[zb]+=1
        mx[zb]=max(mx.get(zb,0), abs(v.co.x))
print("remaining |x|>0.17 by z:", dict(sorted(rows.items())))
print("max |x| by z:", {k: round(v,3) for k,v in sorted(mx.items())})
print("total verts left", len(obj.data.vertices))
