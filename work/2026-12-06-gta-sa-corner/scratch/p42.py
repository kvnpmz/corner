p='kit/cast_export.py'
s=open(p).read()
i=s.index('    if "W" not in prim and "WW" in prim:')
j=s.index('        return out', i)+len('        return out')
new='''    if "W" not in prim and "WW" in prim:
        # a whole-figure skin (the pose tools' own call): WW is (n, joints) weights indexed by the
        # joint itself.  Each vertex follows the joint that holds the most of its weight (every
        # row is one bone, or one bone and a joint's blend partner), transformed by that joint.
        Wd = np.asarray(prim["WW"], np.float64)
        j = Wd.argmax(1)
        wm = Wd.max(1)
        wm = np.where(wm > 0, wm, 1.0)
        out = np.zeros_like(P)
        for g in np.unique(j):
            m = j == g
            out[m] = (M[g][:3, :3] @ P[m].T).T + M[g][:3, 3]
        return out'''
s=s[:i]+new+s[j:]
open(p,'w').write(s)
import ast; ast.parse(s)

p='kit/seat_margin.py'
s=open(p).read()
s=s.replace('''    lift = FLOOR_PAN - float(P0[:, 1].min())
    W = []
    for m in W0:
        m = m.copy()
        m[1, 3] += lift
        W.append(m)''','''    # put the whole body on the pan: the seated pose is a rigid body, so the recovery is a lift
    lift = FLOOR_PAN - float(P0[:, 1].min())
    W = []
    for m in W0:
        m = np.array(m, np.float64).copy()
        m[1, 3] += lift
        W.append(m)''')
open(p,'w').write(s)
ast.parse(s)
print('ok')
