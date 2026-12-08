p='kit/seat_margin.py'
s=open(p).read()
s=s.replace('    base = float(W[R.NAMES.index(\"hips\")][1, 3]) - float(probe[:, 1].min())\n    hy = base\n    W = A.seated_world(A.sit_key(0.0, 0.0, 0.0), hip_y=hy)',
'''    # the pose, skinned, then the nearest seated body that puts its soles on the pan: the hips'
    # joint at the pan plus its own height over the soles (one linear step, then measured back)
    base = float(W[R.NAMES.index("hips")][1, 3]) - float(probe[:, 1].min())
    hy = FLOOR_PAN + base
    W = [np.diag([1.0, 1.0, 1.0, 1.0]) for _ in W]
    W = A.seated_world(A.sit_key(0.0, 0.0, 0.0), hip_y=hy)
    probe = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    hy += FLOOR_PAN - float(probe[:, 1].min())
    W = A.seated_world(A.sit_key(0.0, 0.0, 0.0), hip_y=hy)''')
open(p,'w').write(s)
print('ok' if 'hy += FLOOR_PAN' in s else 'MISS')
