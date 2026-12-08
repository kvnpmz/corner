p='kit/seat_margin.py'
s=open(p).read()
s=s.replace('''    trou = V[fig.FM[np.unique(fig.F[fig.FM == 2])]]
''', '''    trou = V[fig.FM[np.unique(fig.F[fig.FM == 2])]]
    crown = float(V[:, 1].max())
    hip_ring = float(trou[:, 1].max())
''')
s=s.replace('hip=hip, crown=float(V[fig.FM[np.unique(fig.F[fig.FM == 0])], 1].max()),', 'hip=hip, crown=crown, hip_ring=hip_ring,')
s=s.replace('crown %.3f"\n          % (float(V[:, 1].min()), hip, float(V[fig.FM[np.unique(fig.F[fig.FM == 0])], 1].max())))',
            'crown %.3f  (hip-ring %.3f)"\n          % (float(V[:, 1].min()), hip, crown, hip_ring))')
open(p,'w').write(s)
import ast; ast.parse(s); print('ok')
