p='kit/seat_margin.py'
s=open(p).read()
old='''    W = []
    for m in W0:
        m = np.array(m, np.float64).copy()
        m[1, 3] += lift
        W.append(m)'''
assert old in s
new='''    W = []
    for m in W0:
        m = np.array(m, np.float64).copy()
        m[1, 3] = m[1, 3] - lift   # probe
        W.append(m)
    Vp = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    print("    [dbg] lift %.3f  hips %.3f -> %.3f  miny %.3f"
          % (lift, W0[R.NAMES.index("hips")][1, 3], W[R.NAMES.index("hips")][1, 3], float(Vp[:, 1].min())), file=sys.stderr)'''
s=s.replace(old,new)
open(p,'w').write(s)
import ast; ast.parse(s); print('ok')
