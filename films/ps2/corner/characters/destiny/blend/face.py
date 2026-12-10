import bpy, numpy as np, sys
src, out = sys.argv[sys.argv.index("--") + 1:][:2]
d = np.load(src); V, F = d["v"], d["f"]
bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new("body"); me.from_pydata([tuple(p) for p in V], [], [tuple(f) for f in F]); me.update()
ob = bpy.data.objects.new("body", me); bpy.context.collection.objects.link(ob)
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
x, y, z = V.T
w = sst(7.15, 7.6, y) * sst(9.0, 8.6, y) * sst(-0.1, 0.5, z)
g = ob.vertex_groups.new(name="face");
for i in np.nonzero(w > 0.01)[0]: g.add([int(i)], float(w[i]), "REPLACE")
m = ob.modifiers.new("lap", "LAPLACIANSMOOTH"); m.vertex_group = "face"
m.iterations = 12; m.lambda_factor = 0.8; m.lambda_border = 0; m.use_volume_preserve = True
s = ob.modifiers.new("sm", "SMOOTH"); s.vertex_group = "face"; s.factor = 0.5; s.iterations = 6
dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg).to_mesh()
Vn = np.array([v.co[:] for v in e.vertices])
used = np.zeros(len(V), bool); used[np.unique(F)] = True
k = (w > 0.01) & used
Vo = V.copy(); Vo[k] = Vn[k]

ey = d["eyes"][:, 1].mean()
lw = sst(7.1, 7.5, Vo[:, 1]) * sst(ey + 0.2, ey - 0.1, Vo[:, 1]) * sst(-0.3, 0.3, Vo[:, 2])
Vo[:, 0] *= 1 + 0.09 * lw
Vo[:, 1] = Vo[:, 1] + (ey - Vo[:, 1]) * 0.07 * lw

for c in d["eyes"]:
    r = np.linalg.norm(Vo - c, axis=1)
    f = 1 + 0.4 * sst(0.6, 0.25, r)
    Vo = c + (Vo - c) * f[:, None]
np.savez(out, v=Vo); print("moved", np.abs(Vo - V).max())
bpy.ops.wm.save_as_mainfile(filepath=out.replace(".npz", ".blend"))
