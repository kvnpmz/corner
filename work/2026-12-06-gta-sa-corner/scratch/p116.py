import re
p = 'kit/animate.py'
s = open(p).read()
# 1. drop the duplicate ft line
s = s.replace('    ft = SIT["foot"]\n    ft = SIT["foot"]\n', '    ft = SIT["foot"]\n')
# 2. the foot angle relative to the shin: the sole of a shoe hangs in the same frame as the shin's
#    key, so the flat sole is the shin's key undone (0 under the rig), not +90
s = s.replace('        b["foot." + side] = (ft, 0.0, 0.0)   # from the shin, which stands up (see SIT)',
              '        b["foot." + side] = (ft, 0.0, 0.0)   # the shin\'s own key undone: flat (0 = flat)')
s = re.sub(r'^SIT = dict\([^\n]*\)[^\n]*(\n#[^\n]*)*$',
           'SIT = dict(hip_y=0.92, thigh=130.0, shin=-84.0, foot=0.0, lean=2.0, torso=14.0)\n'
           '# MEASURED seat (scratch/p104.py, p106.py, p115.py).  thigh 130 folds the knee up off the\n'
           '# seat and FORWARD (0.5 ahead, 0.29 above the hip); shin -84 hangs the shin down-under\n'
           '# (ankle 0.77 below the hip joint, 0.6 ahead); foot 0 keeps the tread level on the floor\n'
           '# pan (the shoe hangs in the shin\'s frame: measured, +90 tipped it 2.0 m up).  The torso\n'
           '# stays upright: leaning it folded the neck and the crown read the same, and the head\n'
           '# went back through the rear glass.', s, count=1, flags=re.M)
# 3. the torso block back to sit
i = s.index('def sit_key(')
j = s.index('def seated_world(')
blk = s[i:j]
blk = blk.replace('"spine": (SIT["torso"] * 0.4 + breath, 0.0, 0.0),', '"spine": (2.0 + breath, 0.0, 0.0),')
blk = blk.replace('"chest": (SIT["torso"] * 0.6 + breath, 0.0, 0.0),', '"chest": (SIT["torso"] + breath, 0.0, 0.0),')
blk = re.sub(r'"head": \([^\n]*\),', '"head": (-SIT["torso"] * 0.8, head_turn, 0.0),', blk, count=1)
s = s[:i] + blk + s[j:]
open(p, 'w').write(s)
import ast
ast.parse(s)
print([l for l in s.splitlines() if l.startswith('SIT = ')])
