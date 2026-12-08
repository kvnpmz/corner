import ast
p = 'kit/cast_export.py'
s = open(p).read()
line = '    D = [np.linalg.inv(r) @ m for m, r in zip(M, MR)]'
assert line in s
s = s.replace(line, '    D = [m @ np.linalg.inv(r) for m, r in zip(M, MR)]   # M_world @ M_rest^-1: a joint at P moves where its world matrix says')
open(p, 'w').write(s)
ast.parse(s)
print('reverted probe')
