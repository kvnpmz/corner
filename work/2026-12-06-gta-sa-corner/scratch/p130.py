import re
p = 'kit/cast_export.py'
s = open(p).read()
# restore the export skin to the measured-correct form: a matrix about the joint's own rest point
s = re.sub(r"            # M is the WORLD matrix[^\n]*\n[^\n]*\n[^\n]*\n            out\[m\] = \(M\[g\]\[:3, :3\] @ P\[m\]\.T\)\.T \+ M\[g\]\[:3, 3\]",
           "            # M is M_world @ M_rest^-1, a matrix about the joint's own rest position: a rest\n"
           "            # point at the joint maps exactly to the posed joint (measured by hand, scratch/p121.py)\n"
           "            out[m] = (M[g][:3, :3] @ (P[m] - R.REST[g]).T).T + M[g][:3, 3]", s)
open(p, 'w').write(s)
import ast
ast.parse(s)
print('cast_export restored:', 'M[g][:3, :3] @ (P[m] - R.REST[g])' in s)

p = 'kit/seat_margin.py'
s = open(p).read()
i = s.index('def measure_inmemory(who):')
j = s.index('def measure_glb(who):')
new = '''def measure_inmemory(who):
    import animate as A
    import cast_export as CE
    import cast_rig as R
    from cast import Figure
    fig = Figure(**SPECS[who])
    fig.assemble()
    prim = dict(P=fig.V, JJ=fig.J, WW=fig.W)
    # the seat body as animate builds it (soles on the ground line, hip joint 0.92), skinned;
    # then the finished figure the film places: lifted rigidly so the soles stand on the floor
    # pan (0.69), which moves the crown by exactly the lift
    W = A.seated_world(A.sit_key(0.0, 0.0, 0.0))
    V = np.asarray(CE.skin_world(prim, W), np.float64).reshape(-1, 3)
    lift = FLOOR_PAN - float(V[:, 1].min())
    V = V + np.array([0.0, lift, 0.0])
    hip = float(W[R.NAMES.index("hips")][1, 3]) + lift
    # the crown is the head's: the torso bands and the head, never the shoes
    torso = np.unique(fig.F[np.isin(fig.FM, [0, 1, 2, 3])])
    crown = float(V[torso, 1].max())
    head = V[:fig.head_verts]
    own = np.argmax(fig.W, axis=1)
    sh = own == R.NAMES.index("shin.L")
    print("    [seat] soles %.3f -> %.3f (lift %+.3f); hips %.3f (%.3f over the pan); crown %.3f"
          % (FLOOR_PAN - lift, FLOOR_PAN, lift, hip, hip - FLOOR_PAN, crown))
    return dict(actor=who, height=fig.h, source="kinematics",
                hip=hip, crown=crown, crown_seat=crown - (hip - (PAN + HIP_ABOVE_PAN)),
                head_bottom=float(head[:, 1].min()),
                soles=float(V[:, 1].min()), knee_front=float(-V[sh, 2].max()),
                head_back=float(head[:, 2].max()))


'''
s = s[:i] + new + s[j:]
open(p, 'w').write(s)
import ast
ast.parse(s)
print('seat_margin ok')
