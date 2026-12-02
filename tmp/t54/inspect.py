import bpy, sys, os, math
sys.path.insert(0, "/root/.agentcraft/goose/worktrees/workspace/wren-t54/shorts/kit3d")
import soldier
import common

common.reset()
body = soldier._import_base(soldier.BASE_OBJ)
vs = [v.co.copy() for v in body.data.vertices]
xs = [v.x for v in vs]; ys=[v.y for v in vs]; zs=[v.z for v in vs]
print("VERTS", len(vs))
print("BOUNDS x", min(xs), max(xs), "y", min(ys), max(ys), "z", min(zs), max(zs))
# distribution of |x| by z bands
import collections
for z0 in [i*0.2 for i in range(10)]:
    sel=[v for v in vs if z0<=v.z<z0+0.2]
    if sel:
        mx=max(abs(v.x) for v in sel)
        print("band z=%.1f-%.1f n=%d maxabsx=%.3f"%(z0,z0+0.2,len(sel),mx))
# clamp condition count
c=[v for v in vs if abs(v.x)>0.16 and v.z>1.05]
print("CLAMP REGION", len(c), "maxx", max([abs(v.x) for v in c]) if c else None, "zrange", (min(v.z for v in c), max(v.z for v in c)) if c else None)
# Low-z wide verts (exposed candidates)
low=[v for v in vs if abs(v.x)>0.30]
print("ABSX>0.30 count", len(low), "zrange", (min(v.z for v in low), max(v.z for v in low)) if low else None)
