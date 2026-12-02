import bpy, sys, bmesh
sys.path.insert(0, "/root/.agentcraft/goose/worktrees/workspace/wren-t54/shorts/kit3d")
import soldier, common
common.reset()
body = soldier._import_base(soldier.BASE_OBJ)

bm = bmesh.new(); bm.from_mesh(body.data)
def comps(bm, pred):
    seen=set(); out=[]
    verts=[v for v in bm.verts if pred(v)]
    vset=set(verts)
    for v in verts:
        if v in seen: continue
        stack=[v]; seen.add(v); comp=[]
        while stack:
            u=stack.pop(); comp.append(u)
            for e in u.link_edges:
                w=e.other_vert(u)
                if w in vset and w not in seen:
                    seen.add(w); stack.append(w)
        out.append(comp)
    return out

for thr in (0.17, 0.20, 0.25, 0.30):
    cs = comps(bm, lambda v, t=thr: abs(v.co.x) > t)
    cs.sort(key=len, reverse=True)
    print("threshold", thr, "ncomp", len(cs))
    for c in cs[:6]:
        zs=[v.co.z for v in c]; xs=[abs(v.co.x) for v in c]; ys=[v.co.y for v in c]
        print("   n=%d z %.3f..%.3f |x| %.3f..%.3f y %.3f..%.3f" % (
            len(c), min(zs), max(zs), min(xs), max(xs), min(ys), max(ys)))
# edges crossing |x|=0.17: position distribution
cross=[]
for e in bm.edges:
    a,b=e.verts
    if (abs(a.co.x)-0.17)*(abs(b.co.x)-0.17) < 0:
        cross.append(((a.co.z+b.co.z)/2, (a.co.y+b.co.y)/2))
print("edges crossing x=0.17:", len(cross))
if cross:
    zs=sorted(z for z,y in cross); ys=[y for z,y in cross]
    print("  z range %.3f..%.3f  y %.3f..%.3f" % (zs[0], zs[-1], min(ys), max(ys)))
    import collections
    hist=collections.Counter(int(z*10)/10 for z in zs)
    print("  by z:", dict(sorted(hist.items())))
