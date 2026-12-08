import re
p = 'kit/animate.py'
s = open(p).read()
# both thighs pitch forward (+thigh), the left shin hangs -90, the right +90 (measured: the
# right leg's knee reads mirrored), and the tread flat is 150 deg from the shin frame
s = s.replace('SIT = dict(hip_y=0.92, thigh=90.0, shin=-90.0, foot=90.0, lean=2.0, torso=14.0)',
              'SIT = dict(hip_y=0.92, thigh=90.0, shin=-90.0, foot=150.0, lean=2.0, torso=14.0)')
old = '''        b["thigh." + side] = (th, 0.0, 0.0)               # 90: level off the hips
        b["shin." + side] = (sh, 0.0, 0.0)                # -90: hangs straight down from the knee
        b["foot." + side] = (ft, 0.0, 0.0)                # measured: the sole flat on the pan'''
assert old in s, 'leg block changed'
new = '''        # measured on the skinned shoe (scratch/p131.py, p133.py): +thigh carries BOTH knees
        # forward; the left shin hangs at -90 (the right's knee reads mirrored: +90), and the
        # tread lies flat on the pan at 150 deg from the shin's frame, toe edge lowest
        b["thigh." + side] = (th, 0.0, 0.0)
        b["shin." + side] = (sh if side == "L" else -sh, 0.0, 0.0)
        b["foot." + side] = (ft, 0.0, 0.0)'''
s = s.replace(old, new)
open(p, 'w').write(s)
import ast
ast.parse(s)
print([l for l in s.splitlines() if l.startswith('SIT = ')])
