p = 'kit/animate.py'
s = open(p).read()
s = s.replace('SIT = dict(hip_y=0.92, thigh=120.0, shin=-77.0, lean=2.0, torso=14.0)',
              'SIT = dict(hip_y=0.92, thigh=130.0, shin=-84.0, foot=90.0, lean=2.0, torso=14.0)')
s = s.replace('''    th = SIT["thigh"]
    sh = SIT["shin"]''', '''    th = SIT["thigh"]
    sh = SIT["shin"]
    ft = SIT["foot"]''')
s = s.replace('        b["foot." + side] = (90.0, 0.0, 0.0)', '        b["foot." + side] = (ft, 0.0, 0.0)')
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
