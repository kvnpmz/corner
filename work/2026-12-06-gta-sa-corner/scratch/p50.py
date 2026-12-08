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
    # anchored as the exported Sit0 is: soles at 0.000 (no lift).  The crown and the soles are
    # read off that body; the film's anchoring (soles on the floor pan) is a rigid lift of the
    # whole figure and moves the crown by the same amount, so it is computed, not measured.
    W = A.seated_world(A.sit_key(0.0, 0.0, 0.0))
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    hip = float(W[R.NAMES.index("hips")][1, 3])
    head = V[:fig.head_verts]
    trou = V[fig.FM[np.unique(fig.F[fig.FM == 2])]]
    own = np.argmax(fig.W, axis=1)
    sh = own == R.NAMES.index("shin.L")
    print("    [seat] soles %.3f  hips %.3f  crown %.3f"
          % (float(V[:, 1].min()), hip, float(V[fig.FM[np.unique(fig.F[fig.FM == 0])], 1].max())))
    return dict(actor=who, height=fig.h, source="kinematics",
                hip=hip, crown=float(V[fig.FM[np.unique(fig.F[fig.FM == 0])], 1].max()),
                head_bottom=float(head[:, 1].min()),
                soles=float(V[:, 1].min()), knee_front=float(-V[sh, 2].min()),
                head_back=float(head[:, 2].max()))


'''
s=s[:i]+new+s[j:]
open(p,'w').write(s)
import ast; ast.parse(s); print('ok')
