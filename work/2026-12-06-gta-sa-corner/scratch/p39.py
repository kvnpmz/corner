p='kit/cast_export.py'
s=open(p).read()
i=s.index('    if "W" not in prim and "WW" in prim:')
j=s.index('        return out', i)+len('        return out')
new='''    if "W" not in prim and "WW" in prim:
        # a whole-figure skin (the pose tools' own call): WW is (n, joints) weights indexed by the
        # joint itself and JJ, where the exporter gives it, the joint each weight belongs to.  A
        # row's winner is the joint the weight sits under; rows carry one or two non-zero weights.
        Wd = np.asarray(prim["WW"], np.float64)
        Jd = np.asarray(prim.get("JJ", np.zeros_like(Wd)), np.int64)
        out = np.zeros_like(P)
        for vi in range(len(P)):
            for jj in np.nonzero(Wd[vi])[0]:
                g = int(Jd[vi, jj]) if Jd.shape[1] > jj and np.abs(Jd).max() >= len(Wd[vi]) else int(jj)
                out[vi] += (M[g][:3, :3] @ P[vi] + M[g][:3, 3]) * Wd[vi, jj]
        return out'''
s=s[:i]+new+s[j:]
open(p,'w').write(s)
import ast; ast.parse(s); print('ok')
