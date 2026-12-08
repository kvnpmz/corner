p = 'kit/animate.py'
s = open(p).read()
old = '        b["foot." + side] = (ft, 0.0, 0.0)'
assert old in s
s = s.replace(old, '        b["foot." + side] = (ft, 0.0, 0.0)   # from the shin, which stands up (see SIT)')
# and explain the measured geometry next to SIT
import re
s = re.sub(r'^SIT = dict\(([^\n]*)\)$', r'SIT = dict(\1)   # MEASURED seat (scratch/p104.py, p106.py):\n'
           r'# thigh 130 folds the knee 0.5 ahead and ABOVE the hip; shin -84 hangs the shin down-under\n'
           r'# (the ankle 0.77 under the hip joint); foot +90 puts the tread back on the floor (toes 16\n'
           r'# deg up).  Earlier pairs (84/88, 100/30) read +shin as a backward bend - the sign was\n'
           r'# measured wrong on this cast and the legs folded up over the seat', s, count=1, flags=re.M)
open(p, 'w').write(s)
import ast
ast.parse(s)
print([l for l in s.splitlines() if l.startswith('SIT = ')])
