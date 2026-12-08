import re
p = 'kit/animate.py'
s = open(p).read()
s = re.sub(r'^SIT = dict\([^\n]*\)[^\n]*(\n#[^\n]*)*$',
           'SIT = dict(hip_y=0.92, thigh=130.0, shin=-84.0, foot=90.0, lean=30.0, torso=40.0)\n'
           '# MEASURED seat (scratch/p104.py, p106.py, p110.py).  Legs: thigh 130 folds the knee up off\n'
           '# the seat, shin -84 hangs the shin down under it (ankle 0.77 below the hip joint), foot +90\n'
           '# lays the tread back on the floor pan (toes 16 deg up).  Torso: a real low coupe is sat\n'
           '# leaned back (hips 30 deg) with a rounded back (spine+chest 40): crown 1.98 with the soles\n'
           '# on the ground, 0.855 over the hip joint; upright at 14 it read 1.781 and 0.861 over the\n'
           '# hip - the plan wants 0.845.', s, count=1, flags=re.M)
# spine/chest from the torso share, head level
old_head = '"spine": (2.0 + breath, 0.0, 0.0),'
assert old_head in s
s = s.replace(old_head, '"spine": (SIT["torso"] * 0.4 + breath, 0.0, 0.0),')
old_chest = '"chest": (SIT["torso"] + breath, 0.0, 0.0),'
assert old_chest in s
s = s.replace(old_chest, '"chest": (SIT["torso"] * 0.6 + breath, 0.0, 0.0),')
s = re.sub(r'"head": \(-6\.0[^\n]*\)', '"head": (-SIT["torso"] * 0.8 + 6.0, head_turn, 0.0),', s, count=1)
open(p, 'w').write(s)
import ast
ast.parse(s)
print([l for l in s.splitlines() if l.startswith('SIT = ')], '"chest": (SIT["torso"] * 0.6' in s)
