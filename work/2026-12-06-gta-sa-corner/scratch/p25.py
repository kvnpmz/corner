p='kit/seat_margin.py'
s=open(p).read()
i=s.index('def measure_inmemory(who):')
j=s.index('def measure_glb(who):')
new='''def measure_inmemory(who):
    import animate as A
    import cast_export as CE
    import cast_rig as R
    from cast import Figure
    fig = Figure(**SPECS[who])
    fig.assemble()
    prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
    # the pose, skinned, then the seated body that puts its soles on the pan: the hips' joint at
    # the pan plus its own height over the soles.  The seat pose is read relative to the hips, so
    # raising the hips by d raises the soles by exactly d (measured: hip 0.92 -> soles 0.000).
    W0 = A.seated_world(A.sit_key(0.0, 0.0, 0.0))
    P0 = np.asarray(CE.skin_world(prim, W0), np.float64).reshape(-1, 3)
    hy = float(W0[R.NAMES.index("hips")][1, 3]) + (FLOOR_PAN - float(P0[:, 1].min()))
    W = A.seated_world(A.sit_key(0.0, 0.0, 0.0), hip_y=hy)
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    hip = float(W[R.NAMES.index("hips")][1, 3])
    head = V[:fig.head_verts]
    own = np.argmax(fig.W, axis=1)
    sh = own == R.NAMES.index("shin.L")
    print("    [seat] soles on the pan %.2f -> hips %.3f (%.3f over the pan); soles %.3f"
          % (FLOOR_PAN, hip, hip - FLOOR_PAN, float(V[:, 1].min())))
    return dict(actor=who, height=fig.h, source="kinematics",
                hip=hip, crown=float(head[:, 1].max()), head_bottom=float(head[:, 1].min()),
                soles=float(V[:, 1].min()), knee_front=float(-V[sh, 2].min()),
                head_back=float(head[:, 2].max()))


'''
s=s[:i]+new+s[j:]
open(p,'w').write(s)
print('ok')
