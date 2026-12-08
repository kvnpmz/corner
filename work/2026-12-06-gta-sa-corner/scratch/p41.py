p='kit/cast_export.py'
s=open(p).read()
old='((M[g] @ np.append(P[vi], 1.0))[:3]) * Wd[vi, jj]'
assert old in s
s=s.replace(old, '(M[g][:3, :3] @ P[vi] + M[g][:3, 3]) * Wd[vi, jj]')
open(p,'w').write(s)
import ast; ast.parse(s); print('ok')
