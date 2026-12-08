p='kit/cast_export.py'
s=open(p).read()
i=s.index('    if "W" not in prim and "WW" in prim:')
j=s.index('        return out', i)+len('        return out')
new='''    if "W" not in prim and "WW" in prim:
        # a whole-figure skin (the pose tools' own call): WW is (n, joints) weights indexed by the
        # joint itself.  Each vertex follows the joint that holds the most of its weight (every
        # row is one bone, or one bone and a joint's blend partner), transformed by that joint
        # where the joint is, not rotated about the origin.
        Wd = np.asarray(prim["WW"], np.float64)
        j = Wd.argmax(1)
        out = np.zeros_like(P)
        for g in np.unique(j):
            m = j == g
            out[m] = (M[g][:3, :3] @ (P[m] - R.REST[g]).T).T + M[g][:3, 3]
        return out'''
s=s[:i]+new+s[j:]
open(p,'w').write(s)
import ast; ast.parse(s); print('ok')
