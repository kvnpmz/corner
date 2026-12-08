p = 'kit/animate.py'
s = open(p).read()
s = s.replace('SIT = dict(hip_y=0.92, thigh=72.0, shin=66.0, torsion=6.0, lean=2.0, torso=8.0)',
              'SIT = dict(hip_y=0.92, thigh=98.0, shin=40.0, torsion=6.0, lean=2.0, torso=8.0)')
s = s.replace('''        b["shin." + side] = (-sh, 0.0, 0.0)
        b["foot." + side] = (-sh * 0.05, 0.0, 0.0)''',
              '''        b["shin." + side] = (sh, 0.0, 0.0)
        b["foot." + side] = (-(th + sh), 0.0, 0.0)''')
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok', 'thigh=98.0, shin=40.0' in s)
