p = 'kit/animate.py'
s = open(p).read()
s = s.replace('SIT = dict(hip_y=0.92, thigh=98.0, shin=100.0, torsion=6.0, lean=2.0, torso=8.0)',
              'SIT = dict(hip_y=0.92, thigh=90.0, shin=60.0, torsion=6.0, lean=2.0, torso=8.0)')
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
