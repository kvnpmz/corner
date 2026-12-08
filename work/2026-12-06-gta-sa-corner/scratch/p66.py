p = 'kit/animate.py'
s = open(p).read()
s = s.replace('SIT = dict(hip_y=0.92, thigh=98.0, shin=40.0, torsion=6.0, lean=2.0, torso=8.0)',
              'SIT = dict(hip_y=0.92, thigh=98.0, shin=100.0, torsion=6.0, lean=2.0, torso=8.0)')
s = s.replace('''        b["shin." + side] = (sh, 0.0, 0.0)                 # + flares the shin forward: the knee
        b["foot." + side] = (-(th + sh), 0.0, 0.0)         # folds back, the sole stays flat''',
              '''        b["shin." + side] = (sh, 0.0, 0.0)                 # local: + = the shin swings FORWARD
        b["foot." + side] = (th - sh, 0.0, 0.0)            # about the knee (k=100: down and 40
                                                           # forward), the sole flat on the pan''')
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
