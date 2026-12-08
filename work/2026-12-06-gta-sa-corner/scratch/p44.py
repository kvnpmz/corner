p='kit/seat_margin.py'
s=open(p).read()
s=s.replace('        m[1, 3] = m[1, 3] - lift   # probe', '        m[1, 3] += lift')
import re
s=re.sub(r'    Vp = np\.asarray\(CE\.skin_world\(prim, W\), np\.float64\)\.reshape\(-1, 3\)\n    print\("    \[dbg\].*?file=sys\.stderr\)\n', '', s, flags=re.S)
open(p,'w').write(s)
import ast; ast.parse(s)
print('dbg left', '[dbg]' in s)
