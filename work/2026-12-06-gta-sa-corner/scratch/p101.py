p = 'kit/seat_margin.py'
s = open(p).read()
s = s.replace('''    tro
''', '')
old = 'crown = float(V[:, 1].max())'
assert old in s
s = s.replace(old, '''# the TORSO's top, not the shoe's: the shoe verts of a beyond-vertical hinge swing up over the
    # seat (measured, scratch/p99.py), so the crown is the highest point of head, hair and the
    # torso bands (everything but the shoes)
    nonshoe = np.isin(fig.FM[np.unique(fig.F[fig.FM != 4])], [0, 1, 2, 3])
    body = np.unique(fig.F[np.isin(fig.FM, [0, 1, 2, 3])])
    crown = float(V[body, 1].max())''')
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
