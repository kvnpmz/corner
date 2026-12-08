p = 'kit/cast_export.py'
s = open(p).read()
old = '            out[m] = (M[g][:3, :3] @ (P[m] - R.REST[g]).T).T + M[g][:3, 3]'
assert old in s, 'anchor line not found'
new = ('            # M is the WORLD matrix of the joint as the rig fk poses it; applied to the rest\n'
       '            # position itself (the cast is built in the rig\'s own rest frame, cast_rig.REST)\n'
       '            out[m] = (M[g][:3, :3] @ P[m].T).T + M[g][:3, 3]')
s = s.replace(old, new)
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
