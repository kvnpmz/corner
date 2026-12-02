import bpy, sys
sys.path.insert(0, "/root/.agentcraft/goose/worktrees/workspace/wren-t54/shorts/kit3d")
import soldier, common

common.reset()
body = soldier._import_base(soldier.BASE_OBJ)
print("VGROUPS", [g.name for g in body.vertex_groups][:40])
vs = body.data.vertices
sel = [v for v in vs if v.co.z > 1.50 and abs(v.co.x) > 0.18]
print("high lateral verts", len(sel))
if sel:
    import statistics
    print("x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (
        min(v.co.x for v in sel), max(v.co.x for v in sel),
        min(v.co.y for v in sel), max(v.co.y for v in sel),
        min(v.co.z for v in sel), max(v.co.z for v in sel)))
    grp = {}
    for v in sel:
        for g in v.groups:
            grp[body.vertex_groups[g.group].name] = grp.get(body.vertex_groups[g.group].name, 0) + 1
    print("groups", grp)
# also all group vertex counts
cnt = {g.name: 0 for g in body.vertex_groups}
for v in vs:
    for g in v.groups:
        cnt[body.vertex_groups[g.group].name] += 1
print("group counts", {k: v for k, v in cnt.items() if v})
