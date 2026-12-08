p='kit/seat_margin.py'
s=open(p).read()
old_start = s.index('    W0 = A.seated_world(A.sit_key(0.0, 0.0, 0.0))')
old_end = s.index('    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)')
new = '''    W0 = A.seated_world(A.sit_key(0.0, 0.0, 0.0))
    P0 = np.asarray(CE.skin_world(prim, W0), np.float64).reshape(-1, 3)
    lift = FLOOR_PAN - float(P0[:, 1].min())
    W = []
    for m in W0:
        m = m.copy()
        m[1, 3] += lift
        W.append(m)
'''
s = s[:old_start] + new + s[old_end:]
open(p,'w').write(s)
print('ok')
