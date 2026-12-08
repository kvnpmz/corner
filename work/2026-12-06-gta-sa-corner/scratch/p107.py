import re
p = 'kit/animate.py'
s = open(p).read()
s = re.sub(r'^SIT = dict\([^\n]*\)$',
           'SIT = dict(hip_y=0.92, thigh=130.0, shin=-84.0, foot=90.0, lean=2.0, torso=14.0)',
           s, count=1, flags=re.M)
open(p, 'w').write(s)
import ast
ast.parse(s)
print([l for l in s.splitlines() if l.startswith('SIT = ')])
