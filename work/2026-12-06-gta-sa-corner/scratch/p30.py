import ast
p = 'kit/cast_export.py'
s = open(p).read()
line = '    D = [m @ np.linalg.inv(r) for m, r in zip(M, MR)]'
assert line in s, 'line missing'
s = s.replace(line, '    D = [np.linalg.inv(r) @ m for m, r in zip(M, MR)]')
open(p, 'w').write(s)
ast.parse(s)
print('ok')
