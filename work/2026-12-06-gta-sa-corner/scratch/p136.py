import re
p = 'kit/animate.py'
s = open(p).read()
# torso transform is clean at load; the LIFT below is what turns it (measured: with any hip_y
# override the chest's set reads yaw 90) - so the rig's world is the torso's world
s = s.replace('"spine": (2.0 + breath, 0.0, 0.0),', '"spine": (2.0 + breath, 0.0, 0.0),   # raw rig keys: measured flat at load')
s = s.replace('"chest": (SIT["torso"] + breath, 0.0, 0.0),', '"chest": (SIT["torso"] + breath, 0.0, 0.0),')
s = s.replace('"head": (-SIT["torso"] * 0.8, head_turn, 0.0),', '"head": (-SIT["torso"] * 0.8, head_turn, 0.0),')
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
