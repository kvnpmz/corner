import re
p = 'kit/animate.py'
s = open(p).read()
s = re.sub(r'^SIT = dict\([^\n]*\)[^\n]*(\n#[^\n]*)*$',
           'SIT = dict(hip_y=0.92, thigh=130.0, shin=-84.0, foot=62.0, lean=2.0, torso=14.0)\n'
           '# MEASURED seat (scratch/p104.py, p115.py, p117.py).  thigh 130 folds the knee up off the\n'
           '# seat and forward; shin -84 hangs the shin down-under (ankle 0.6 ahead, 0.35 below the\n'
           '# knee); foot 62 lays the tread flat on the floor pan (shoe verts 0.62..0.84, parallel to\n'
           '# the rig: 62 puts the sole under the ankle).  The torso stays upright.', s, count=1, flags=re.M)
open(p, 'w').write(s)
import ast
ast.parse(s)
print([l for l in s.splitlines() if l.startswith('SIT = ')])
