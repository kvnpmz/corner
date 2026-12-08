p = 'kit/animate.py'
s = open(p).read()
s = s.replace('SIT = dict(hip_y=0.92, thigh=98.0, shin=40.0, torsion=6.0, lean=2.0, torso=8.0)',
              'SIT = dict(hip_y=0.92, thigh=90.0, shin=-90.0, lean=2.0, torso=8.0)')
i = s.index('    b = bones_of(key)\n    for side in ("L", "R"):\n        # measured')
j = s.index('    del b["__hip_y"]')
new = '''    b = bones_of(key)
    for side in ("L", "R"):
        # measured (scratch/p91.py, on the shoe verts): the knee is a hinge that folds BACKWARD
        # from the thigh, so a shin hanging straight down under a level thigh is -thigh (90 -> -90:
        # knee 0.43 m ahead and level with the hip, ankle 0.43 ahead and 0.51 below it, the sole
        # flat on the pan); +shin would raise the shin up-forward off the thigh's line
        b["thigh." + side] = (th, 0.0, 0.0)
        b["shin." + side] = (sh, 0.0, 0.0)
        b["foot." + side] = (-(th + sh), 0.0, 0.0)         # the shin's world angle undone: flat sole
'''
s = s[:i] + new + s[j:]
open(p, 'w').write(s)
import ast
ast.parse(s)
print('ok')
