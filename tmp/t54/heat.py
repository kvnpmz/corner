import bpy, sys, math
sys.path.insert(0, "/root/.agentcraft/goose/worktrees/workspace/wren-t54/shorts/kit3d")
import soldier, common

common.reset()
body = soldier._import_base(soldier.BASE_OBJ)
vs = [v.co.copy() for v in body.data.vertices]
print("nverts", len(vs))
# occupancy heatmap: rows = z bands 0.05, cols = |x| bins 0.02
import collections
zb = 0.05; xb = 0.02
grid = collections.Counter()
for v in vs:
    grid[(int(v.z/zb), int(abs(v.x)/xb))] += 1
zmax = int(1.8/zb); xmax = int(0.6/xb)+1
print("    " + "".join(str(i%10) for i in range(xmax)))
for zi in range(zmax):
    row = "".join("#" if grid[(zi,xi)]>0 else "." for xi in range(xmax))
    print("%.2f %s" % (zi*zb, row))
EOF_MARKER = None
