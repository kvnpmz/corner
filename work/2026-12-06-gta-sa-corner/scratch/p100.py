p = 'kit/animate.py'
s = open(p).read()
s = s.replace('SIT = dict(hip_y=0.92, thigh=80.0, shin=-80.0, lean=2.0, torso=8.0)',
              'SIT = dict(hip_y=0.92, thigh=80.0, shin=-80.0, lean=2.0, torso=14.0)')
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
