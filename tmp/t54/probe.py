import bpy, sys
sys.path.insert(0, "/root/.agentcraft/goose/worktrees/workspace/wren-t54/shorts/kit3d")
import soldier, common
common.reset()
body = soldier._import_base(soldier.BASE_OBJ)
vs = [v.co.copy() for v in body.data.vertices]
for z0, z1 in [(0.25,0.30),(0.30,0.35),(0.40,0.45),(0.45,0.50),(0.50,0.55),(0.60,0.65),(0.70,0.75)]:
    sel=[v for v in vs if z0<=v.z<z1 and abs(v.x)>0.18]
    if not sel: continue
    print("z %.2f-%.2f n=%d |x| %.3f..%.3f  y %.3f..%.3f" % (
        z0,z1,len(sel), min(abs(v.x) for v in sel), max(abs(v.x) for v in sel),
        min(v.y for v in sel), max(v.y for v in sel)))
# what is the torso half width at each z (max |x| of verts with |y|<0.05)
print("--- torso profile (|y|<0.05)")
for zi in range(0,18):
    z0=zi*0.1; z1=z0+0.1
    sel=[abs(v.x) for v in vs if z0<=v.z<z1 and abs(v.y)<0.05]
    if sel: print("z %.1f maxabsx %.3f"%(z0,max(sel)))
