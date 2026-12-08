p='kit/cast_export.py'
s=open(p).read()
old='g = int(Jd[vi, jj]) if Jd.shape[1] > jj and np.abs(Jd).max() >= len(Wd[vi]) else int(jj)'
assert old in s
s=s.replace(old, 'g = int(Jd[vi, jj]) if int(np.abs(Jd[vi]).max()) >= len(Wd[vi]) else int(jj)')
open(p,'w').write(s)
import ast; ast.parse(s); print('ok')
