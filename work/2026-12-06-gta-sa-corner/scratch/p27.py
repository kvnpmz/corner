p='kit/seat_margin.py'
s=open(p).read()
i=s.index('def measure_glb(who):')
j=s.index('def main():')
new='''def measure_glb(who):
    """the baked Sit0.glb, by parts: the exporter names each primitive's material (skin, shirt,
    trousers, hair, shoe); a build that wrote them all as one skin is read as a whole instead"""
    import glbmesh
    p = os.path.join(ROOT, "media", "cast", "%s_Sit0.glb" % who)
    tris = glbmesh.triangles(p)
    parts = {}
    for t in tris:
        parts.setdefault(t["material"], []).append(t["V"])
    allv = np.concatenate([t["V"] for t in tris]).reshape(-1, 3)
    out = dict(actor=who, source="glb:" + os.path.relpath(p, ROOT),
               crown_glb=float(allv[:, 1].max()), sole_glb=float(allv[:, 1].min()),
               parts_glb=",".join(sorted(parts)))
    if "hair" in parts:
        crown = np.concatenate(parts["hair"])[:, 1].max()
        trou = np.concatenate(parts["trousers"])
        out.update(crown_glb=float(crown), hip_glb=float(trou[:, 1].max()),
                   crown_above_hip_glb=float(crown) - float(trou[:, 1].max()))
    return out


'''
s=s[:i]+new+s[j:]
s=s.replace('''        if "crown_glb" in m:
            print("         %s: crown %.3f  hip %.3f  crown-hip %.3f  shoe sole %.3f"
                  % (m["source"], m["crown_glb"], m["hip_glb"], m["crown_above_hip_glb"],
                     m["shirt_collar_shoes"]))''','''        if "crown_glb" in m:
            print("         %s: crown %.3f  sole %.3f  crown-hip %s  (parts %s)"
                  % (m["source"], m["crown_glb"], m["sole_glb"],
                     ("%.3f" % m["crown_above_hip_glb"]) if "crown_above_hip_glb" in m else "-",
                     m["parts_glb"]))''')
open(p,'w').write(s)
import ast; ast.parse(s); print('ok')
